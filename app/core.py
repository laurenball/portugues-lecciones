"""Shared logic: config, database, calling Claude, generating lessons (Brazilian Portuguese, beginner)."""
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LESSONS = DATA / "lessons"
DB_PATH = DATA / "portugues.db"
CONFIG_PATH = ROOT / "config.json"
LOCK = DATA / "generating.lock"
AUDIO = DATA / "audio"
TTS = ROOT / "tts"  # local Kokoro install, see tts/setup.sh

DEFAULT_CONFIG = {
    "port": 8644,
    "morning_hour": 7,          # first reminder from this hour
    "quiet_hour": 22,           # no reminders after this hour
    "snooze_minutes": 120,       # reminder repeats at most every 2 hours
    "start_level": "A1+",        # where the level ladder starts; it then moves by itself (see LEVELS)
    "claude_path": shutil.which("claude") or next(
        (p for p in (str(Path.home() / ".local/bin/claude"), "/opt/homebrew/bin/claude", "/usr/local/bin/claude")
         if Path(p).exists()), "claude"),
    # Voice for whole lines: "kokoro" (local open-source model, needs tts/setup.sh), "mac" (the browser's
    # built-in voices, no setup) or "none". Single words always use the browser's voice.
    "voice": "kokoro",
    "kokoro_lang": "p",
    # Kokoro has one Brazilian female voice, so Dona Cida is Bia's voice, a little slower.
    "kokoro_voices": {"Alex": ["pm_alex", 1.0], "Bia": ["pf_dora", 1.0], "Cida": ["pf_dora", 0.88]},   # speaker name contains key -> [voice, speed]
    "kokoro_default": ["pf_dora", 1.0],
    "lesson_model": "",         # "" = your default Claude model
    "quick_model": "haiku",     # used for click-to-explain (fast)
}


def config():
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        cfg.update(json.loads(CONFIG_PATH.read_text()))
    return cfg


def today():
    return dt.date.today().isoformat()


def now_iso():
    return dt.datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- database

SCHEMA = """
CREATE TABLE IF NOT EXISTS lessons (
  date TEXT PRIMARY KEY,
  title TEXT,
  word_count INTEGER,
  created_at TEXT,
  opened_at TEXT,
  completed_at TEXT,
  quiz_score TEXT
);
CREATE TABLE IF NOT EXISTS words (
  id INTEGER PRIMARY KEY,
  term TEXT NOT NULL,
  norm TEXT NOT NULL UNIQUE,
  kind TEXT DEFAULT 'word',          -- word | phrase
  meaning TEXT,
  register TEXT,                     -- neutro | coloquial | gíria
  note TEXT,
  context TEXT,
  first_date TEXT,
  last_marked TEXT,
  times_marked INTEGER DEFAULT 1,
  times_reused INTEGER DEFAULT 0,
  last_reused TEXT,
  known INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS marks (
  date TEXT, norm TEXT, PRIMARY KEY (date, norm)
);
CREATE TABLE IF NOT EXISTS taught (
  term TEXT, kind TEXT, date TEXT, PRIMARY KEY (term, kind)
);
CREATE TABLE IF NOT EXISTS writing (
  date TEXT PRIMARY KEY, prompt TEXT, answer TEXT, feedback TEXT, created_at TEXT
);
CREATE TABLE IF NOT EXISTS explain_cache (
  key TEXT PRIMARY KEY, value TEXT
);
CREATE TABLE IF NOT EXISTS state (
  key TEXT PRIMARY KEY, value TEXT
);
"""


def db():
    DATA.mkdir(exist_ok=True)
    LESSONS.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    if "feel" not in [r[1] for r in con.execute("PRAGMA table_info(lessons)")]:
        con.execute("ALTER TABLE lessons ADD COLUMN feel TEXT")  # too hard / just right / too easy
    return con


def get_state(con, key, default=None):
    row = con.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set_state(con, key, value):
    con.execute("INSERT OR REPLACE INTO state(key,value) VALUES(?,?)", (key, value))
    con.commit()


def norm(term):
    t = term.strip().lower()
    t = re.sub(r"^[¿¡\"'“”«»(\[]+|[?!.,;:\"'“”«»)\]…]+$", "", t)
    return re.sub(r"\s+", " ", t)


# ---------------------------------------------------------------- claude

def ask_claude(prompt, system, model=""):
    """Run `claude -p` with no tools and return the parsed JSON it produces."""
    cfg = config()
    cmd = [cfg["claude_path"], "-p", "--tools", "", "--no-session-persistence",
           "--strict-mcp-config", "--output-format", "text",
           "--system-prompt", system]
    if model:
        cmd += ["--model", model]
    env = dict(os.environ)
    # Always use the Claude subscription Claude Code is logged in with, never pay-per-use API billing.
    for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        env.pop(key, None)
    env["PATH"] = f"{Path(cfg['claude_path']).parent}:/opt/homebrew/bin:/usr/bin:/bin:" + env.get("PATH", "")
    out = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                         timeout=600, cwd=str(DATA), env=env)
    if out.returncode != 0:
        raise RuntimeError(f"claude failed: {out.stderr.strip() or out.stdout.strip()}")
    return extract_json(out.stdout)


def extract_json(text):
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1).strip()
    start = min([i for i in (text.find("{"), text.find("[")) if i != -1], default=0)
    # raw_decode stops at the end of the JSON, so a note Claude adds after it doesn't break parsing
    return json.JSONDecoder().raw_decode(text[start:])[0]


# ---------------------------------------------------------------- lessons

LESSON_SYSTEM = """You write daily Brazilian Portuguese lessons for one adult BEGINNER in Portuguese, whose native language is Spanish. Every translation, explanation, question and instruction is written in normal, natural Spanish, exactly as you would write it for a native Spanish speaker: neutral Latin American Spanish, never simplified, no English anywhere. You output ONLY a JSON object, no prose, no code fences.

The ongoing story (slice of life, keep continuity), set in Rio de Janeiro:
- Alex — just moved to Rio from abroad, a beginner at Portuguese like the learner. Speaks very simple, sometimes slightly wrong Portuguese; the others gently correct or rephrase. Curious about everything.
- Bia (Beatriz, 27) — carioca, works at a café-bookshop in Botafogo. Friendly and patient, speaks naturally but slows down and explains things simply for Alex.
- Dona Cida (60s) — Alex's neighbour, runs the corner juice bar (suco, açaí, pão de queijo). Warm, chatty, motherly, full of everyday sayings.
Scenes from everyday life in Rio: the padaria, the juice bar, the beach, the metrô and ônibus, the feira, buying things, weather, food, phones/WhatsApp, small talk with neighbours.

Language rules:
- Brazilian Portuguese as it is really spoken: "você" (not "tu"), "a gente" for "we" where natural, everyday contractions like "tá" and "pra" (glossed). Not European Portuguese.
- Mostly very common vocabulary in short, natural spoken sentences. Introduce only 3-6 genuinely new useful words per lesson and repeat them.
- Natural, friendly speech, not a textbook. A little slang is fine when glossed.
- Accents and spelling must be correct (á â ã à ç é ê í ó ô õ ú).

Teaching through Spanish:
- Use Spanish as a bridge. Point out cognates that make Portuguese easy, and flag false friends (falsos amigos) clearly when they appear (e.g. esquisito = raro, not exquisito; polvo = pulpo; borracha = goma; exquisito → gostoso; embaraçada = avergonzada; salada/oficina/apelido/largo/ninho...).
- In notes, briefly mention where Portuguese differs from Spanish: spelling (ão/ões ↔ ión/iones, nh ↔ ñ, lh ↔ ll, ç), pronunciation (nasal vowels, open/closed e and o, carioca "s" and "r", "te/de" said as "tchi/dji"), and grammar (contractions like no/na/do/da/pelo, a gente, você with the third person, ir + infinitive without "a", the personal infinitive, ter vs. haver).
- Don't over-explain what works the same as in Spanish; spend the explanation on what's different."""

LESSON_SHAPE = """{
  "title": "short Portuguese title",
  "scene": "1-2 short, simple sentences setting the scene in Portuguese",
  "scene_en": "Spanish translation of scene",
  "lines": [
    {"speaker": "Alex|Bia|Dona Cida", "text": "...", "en": "natural Spanish translation", "lit": "literal word-by-word Spanish"}
  ],
  "glossary": [
    {"term": "exact word or multi-word expression as it appears in the text", "meaning": "Spanish meaning in this context", "register": "neutro|coloquial|gíria", "note": "short usage note in Spanish, optional (e.g. base form, gender, a contraction, a false friend or a difference from Spanish)"}
  ],
  "expressao_do_dia": [
    {"term": "a common everyday Brazilian expression that appears in the dialogue", "meaning": "Spanish meaning or the closest Spanish expression", "example": "another simple example sentence", "example_en": "its Spanish translation", "note": "when people say it, in Spanish"}
  ],
  "grammar_note": {"title": "...", "body": "short, beginner-friendly explanation in Spanish with Portuguese examples (a structure seen in the text), comparing it with Spanish"},
  "questions": [
    {"q": "simple comprehension question in Spanish", "options": ["a", "b", "c"], "answer": 0, "explain": "short explanation in Spanish"}
  ],
  "writing": {"prompt": "a tiny task in Spanish: write 1-2 short sentences in Portuguese, tied to the scene", "hint": "words they can use, in Portuguese with Spanish"},
  "review_words_used": ["review words you actually worked in"],
  "story_summary": "updated running summary of the whole series so far, max 120 words, English (internal note, never shown)"
}"""


def review_candidates(con, n=6):
    """Marked words not yet known — least recently reused first, with simple spacing."""
    rows = con.execute(
        """SELECT term, meaning, times_reused, last_reused FROM words
           WHERE known=0 ORDER BY COALESCE(last_reused,'') ASC, times_marked DESC"""
    ).fetchall()
    out = []
    t = dt.date.today()
    for r in rows:
        gap = [1, 2, 4, 7, 14, 30][min(r["times_reused"], 5)]
        if r["last_reused"] and (t - dt.date.fromisoformat(r["last_reused"])).days < gap:
            continue
        out.append(r)
        if len(out) >= n:
            break
    return out


def unknown_rate(con, days=7):
    rows = con.execute(
        """SELECT l.date, l.word_count, COUNT(m.norm) AS marked FROM lessons l
           LEFT JOIN marks m ON m.date=l.date WHERE l.opened_at IS NOT NULL
           GROUP BY l.date ORDER BY l.created_at DESC LIMIT ?""", (days * 2,)).fetchall()
    words = sum(r["word_count"] or 0 for r in rows)
    if not words:
        return None
    return sum(r["marked"] for r in rows) / words


# The level moves by itself, and deliberately slowly: a lesson that's too hard is worse than one a bit too easy.
# The share of words marked only shows whether lessons fit the current level (they're written to fit it),
# not that the level is mastered, so on its own it never moves the level up. The clearest signal is the
# rating at the end of each lesson: too hard / just right / too easy.
#
# First CALIBRATION_DAYS of using the app, to find the right starting point quickly:
#   up:   2 of the last 3 lessons at this level rated "too easy", none "too hard"
#   down: the last lesson rated "too hard", or over DOWN_ABOVE of words marked in the last 2
# After that (a step is months of work):
#   up:   ALL of: at least the level's minimum days and UP_LESSONS worked lessons at this level; across the last
#         15: under UP_BELOW of words marked, quiz answers at least 85% right, no "too hard" rating, and
#         (if any writing was done) on average at most 1.5 corrections per answer
#   down: 2 of the last 5 lessons rated "too hard", or over DOWN_ABOVE of words marked across the last 5
# "Worked" lessons are ones finished, rated, or with a word marked; skimmed lessons don't count.
LEVELS = [  # (name, what it means for the writer, dialogue length in words, minimum days at this level before moving up)
    ("A1", "absolute beginner (A1): very short lines, present tense, the most common everyday words", 90, 60),
    ("A1+", "beginner (A1, moving towards A2): short lines, present tense, 'ir' + infinitive for plans", 120, 60),
    ("A2", "elementary (A2): the pretérito perfeito starts to appear, a few more everyday topics", 140, 75),
    ("A2+", "elementary (A2+): pretérito perfeito and imperfeito mixed, longer exchanges, a few common idioms", 170, 75),
    ("B1", "intermediate (B1): natural pace, opinions and plans, more idioms and gíria", 210, 90),
    ("B1+", "intermediate (B1+): subjuntivo in common phrases, more slang, less simplification", 240, 120),
    ("B2", "upper intermediate (B2): natural speed and vocabulary, hardly any simplification", 280, 120),
]
UP_BELOW, DOWN_ABOVE = 0.06, 0.2
CALIBRATION_DAYS, UP_LESSONS = 21, 30


def current_level(con):
    start = next((i for i, l in enumerate(LEVELS) if l[0] == config()["start_level"]), 0)
    return int(get_state(con, "level", start))


def _days_since(iso):
    return (dt.date.today() - dt.date.fromisoformat(iso[:10])).days


def update_level(con):
    """Move at most one step up or down the ladder; see the rules above LEVELS."""
    idx = current_level(con)
    since = get_state(con, "level_since", "")
    rows = [r for r in con.execute(
        """SELECT l.created_at, l.word_count, l.completed_at, l.quiz_score, l.feel,
                  (SELECT COUNT(*) FROM marks m WHERE m.date=l.date) AS marked,
                  (SELECT feedback FROM writing w WHERE w.date=l.date) AS writing
           FROM lessons l WHERE l.opened_at IS NOT NULL AND l.created_at > ? ORDER BY l.created_at DESC""", (since,))
        if r["completed_at"] or r["marked"] or r["feel"]]
    feels = [r["feel"] for r in rows]

    def marked(rs):
        words = sum(r["word_count"] or 0 for r in rs)
        return sum(r["marked"] for r in rs) / words if words else 0

    def quiz(rs):
        scores = [tuple(map(int, r["quiz_score"].split("/"))) for r in rs if r["quiz_score"]]
        asked = sum(b for _, b in scores)
        return (sum(a for a, _ in scores) / asked if asked else None), len(scores)

    def corrections(rs):
        counts = []
        for r in rs:
            try:
                counts.append(len(json.loads(r["writing"]).get("notes", [])))
            except Exception:
                pass
        return sum(counts) / len(counts) if counts else 0

    first = con.execute("SELECT MIN(created_at) FROM lessons").fetchone()[0] or now_iso()
    new = idx
    if _days_since(first) < CALIBRATION_DAYS:
        if feels[:1] == ["hard"] or (len(rows) >= 2 and marked(rows[:2]) > DOWN_ABOVE):
            new = idx - 1
        elif feels[:3].count("easy") >= 2 and "hard" not in feels[:3]:
            new = idx + 1
    else:
        last15 = rows[:15]
        right, quizzes = quiz(last15)
        at_level = _days_since(since or (rows[-1]["created_at"] if rows else now_iso()))
        if feels[:5].count("hard") >= 2 or (len(rows) >= 5 and marked(rows[:5]) > DOWN_ABOVE):
            new = idx - 1
        elif (at_level >= LEVELS[idx][3] and len(rows) >= UP_LESSONS and marked(last15) < UP_BELOW
              and quizzes >= 5 and right >= 0.85 and "hard" not in feels[:15] and corrections(last15) <= 1.5):
            new = idx + 1
    new = max(0, min(len(LEVELS) - 1, new))
    if new != idx:
        set_state(con, "level", str(new))
        set_state(con, "level_since", now_iso())
    return new


def feel_note(con):
    """The learner's own rating of the last rated lesson, to fine-tune the next one."""
    row = con.execute("SELECT feel FROM lessons WHERE feel IS NOT NULL ORDER BY created_at DESC LIMIT 1").fetchone()
    return {"hard": " The learner said the last lesson was TOO HARD: make this one clearly easier, shorter lines, fewer new words.",
            "easy": " The learner said the last lesson was too easy: stretch a little more, but stay within this level."}.get(row["feel"] if row else "", "")


def build_lesson_prompt(con, lesson_id=None):
    cfg = config()
    extra = "" if not lesson_id or len(lesson_id) == 10 else " This is a bonus extra episode today: continue right where the last one left off (same day in the story) or jump a few hours later."
    level_name, level_desc, target_words = LEVELS[current_level(con)][:3]
    summary = get_state(con, "story_summary", "The series is just starting: Alex moved into an apartment in Botafogo last week. Dona Cida runs the juice bar downstairs, and Alex keeps going to the café-bookshop where Bia works.")
    recent = [r["title"] for r in con.execute("SELECT title FROM lessons ORDER BY created_at DESC LIMIT 5")]
    expr = [r["term"] for r in con.execute("SELECT term FROM taught WHERE kind='expressao' ORDER BY date DESC LIMIT 60")]
    grammar = [r["term"] for r in con.execute("SELECT term FROM taught WHERE kind='grammar' ORDER BY date DESC LIMIT 20")]
    review = review_candidates(con)
    rate = unknown_rate(con)
    writing = con.execute("SELECT feedback FROM writing ORDER BY date DESC LIMIT 3").fetchall()
    mistakes = []
    for w in writing:
        try:
            mistakes += [n.get("why", "") for n in json.loads(w["feedback"]).get("notes", [])][:3]
        except Exception:
            pass

    if rate is None:
        difficulty = "No data yet — very gentle, absolute-beginner friendly (lesson 1-ish)."
    elif rate > 0.20:
        difficulty = f"Learner marked {rate:.0%} of words as unknown recently — make it EASIER: shorter lines, more repetition, fewer new words (target 10-15%)."
    elif rate < 0.08:
        difficulty = f"Learner marked only {rate:.0%} of words as unknown recently — make it slightly HARDER: a few more new words, slightly longer sentences."
    else:
        difficulty = f"Learner marked {rate:.0%} of words unknown recently — good level, keep it."

    difficulty += feel_note(con)
    return f"""Write today's lesson ({dt.date.today():%A %d %B %Y}).

Level: {level_desc}. Dialogue length: about {target_words} words total across {target_words // 15}-{target_words // 11} lines. Keep it SHORT — one small scene.{extra}
Fine-tuning within this level: {difficulty}

Story so far: {summary}
Recent episode titles (don't repeat these scenes): {recent or 'none'}

Words the learner marked as unknown — weave these naturally into the dialogue as review (use as many as fit naturally, at least 3 if available):
{json.dumps([{'term': r['term'], 'meaning': r['meaning']} for r in review], ensure_ascii=False) if review else 'none yet'}

Expressions already taught as "expressão do dia" (pick ONE new one, and it must appear in the dialogue): {expr or 'none yet'}
Grammar notes already covered (pick a new topic): {grammar or 'none yet'}
Recent writing mistakes to gently target (optional): {mistakes or 'none yet'}

Glossary: include an entry for every word or expression a beginner might not know (usually 15-30), especially contractions, verb forms and slang. Use the exact form as it appears in the text.
Questions: exactly 2 multiple-choice comprehension questions, in Spanish (the options too).
Everything for the learner (translations, meanings, notes, grammar, questions, writing task) is in Spanish, never English.

Return JSON with exactly this shape:
{LESSON_SHAPE}"""


def lesson_path(date):
    return LESSONS / f"{date}.json"


def load_lesson(date):
    p = lesson_path(date)
    return json.loads(p.read_text()) if p.exists() else None


def tts_text(line):
    return line["text"]


def make_audio(lesson, lesson_id):
    """With "voice": "kokoro", render each line to data/audio/<lesson id>/<n>.wav using tts/ (local).
    Failures are logged, never fatal: the page falls back to the Mac's voice for any line without a file."""
    cfg = config()
    py = TTS / ".venv" / "bin" / "python"
    if cfg["voice"] != "kokoro" or not py.exists():
        return
    request = {"voices": cfg["kokoro_voices"], "default": cfg["kokoro_default"],
               "lines": [{"speaker": l.get("speaker", ""), "text": tts_text(l)} for l in lesson["lines"]]}
    espeak = next((p for p in ("/opt/homebrew/lib/libespeak-ng.dylib", "/usr/local/lib/libespeak-ng.dylib")
                   if Path(p).exists()), "/opt/homebrew/lib/libespeak-ng.dylib")  # Apple Silicon / Intel Homebrew
    env = dict(os.environ, HF_HUB_OFFLINE="1", PHONEMIZER_ESPEAK_LIBRARY=espeak)
    env["PATH"] = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:" + env.get("PATH", "")
    try:
        out = subprocess.run([str(py), str(TTS / "speak.py"), cfg["kokoro_lang"], str(AUDIO / lesson_id)],
                             input=json.dumps(request, ensure_ascii=False), capture_output=True, text=True,
                             timeout=600, env=env)
        if out.returncode != 0:
            print(f"audio failed for {lesson_id}: {out.stderr.strip()[-400:]}")
    except Exception as e:
        print(f"audio failed for {lesson_id}: {e}")


def audio_lines(lesson_id, n):
    return [(AUDIO / lesson_id / f"{i}.wav").exists() for i in range(n)]


def count_words(lesson):
    return sum(len(re.findall(r"[^\W\d_]+", l["text"])) for l in lesson["lines"])


def generate(date=None, force=False):
    """Generate the lesson for `date` (default today). Returns the lesson dict."""
    date = date or today()
    if lesson_path(date).exists() and not force:
        return load_lesson(date)
    if LOCK.exists() and (dt.datetime.now().timestamp() - LOCK.stat().st_mtime) < 900:
        return None  # someone else is generating
    DATA.mkdir(exist_ok=True)
    LOCK.write_text(now_iso())
    try:
        con = db()
        lesson = None
        for attempt in range(2):
            try:
                level = LEVELS[update_level(con)][0]
                lesson = ask_claude(build_lesson_prompt(con, date), LESSON_SYSTEM, config()["lesson_model"])
                assert lesson.get("lines") and lesson.get("glossary")
                break
            except Exception as e:
                last = e
        if lesson is None:
            raise RuntimeError(f"lesson generation failed: {last}")
        lesson["date"] = date
        lesson["level"] = level
        make_audio(lesson, date)  # before saving, so the lesson appears with its audio ready
        LESSONS.mkdir(exist_ok=True)
        lesson_path(date).write_text(json.dumps(lesson, ensure_ascii=False, indent=2))
        con.execute("INSERT OR REPLACE INTO lessons(date,title,word_count,created_at) VALUES(?,?,?,?)",
                    (date, lesson.get("title"), count_words(lesson), now_iso()))
        day = date[:10]
        for x in lesson.get("expressao_do_dia", []):
            con.execute("INSERT OR IGNORE INTO taught VALUES(?,?,?)", (x["term"], "expressao", date))
        if lesson.get("grammar_note"):
            con.execute("INSERT OR IGNORE INTO taught VALUES(?,?,?)", (lesson["grammar_note"]["title"], "grammar", date))
        for term in lesson.get("review_words_used", []):
            con.execute("UPDATE words SET times_reused=times_reused+1, last_reused=? WHERE norm=?", (day, norm(term)))
        if lesson.get("story_summary"):
            set_state(con, "story_summary", lesson["story_summary"])
        con.commit()
        return lesson
    finally:
        LOCK.unlink(missing_ok=True)


# ---------------------------------------------------------------- explain / writing

EXPLAIN_SYSTEM = """You are a concise, patient Brazilian Portuguese tutor for a native Spanish speaker who is a beginner in Portuguese. Answer in normal, natural Spanish, as for a native speaker; never English. Output ONLY JSON, no code fences."""


def explain(term, context):
    key = norm(term) + "||" + context
    con = db()
    row = con.execute("SELECT value FROM explain_cache WHERE key=?", (key,)).fetchone()
    if row:
        return json.loads(row["value"])
    res = ask_claude(
        f"""Explain the Brazilian Portuguese word or phrase "{term}" as used in this sentence: "{context}"
Return JSON: {{"meaning": "Spanish meaning in this context", "register": "neutro|coloquial|gíria", "base_form": "dictionary form / infinitive if different, else empty", "note": "one short sentence in Spanish for a beginner: grammar, gender, a contraction, the fuller form, or a false friend / difference from Spanish"}}""",
        EXPLAIN_SYSTEM, config()["quick_model"])
    con.execute("INSERT OR REPLACE INTO explain_cache VALUES(?,?)", (key, json.dumps(res, ensure_ascii=False)))
    con.commit()
    return res


WRITING_SYSTEM = """You are a warm, encouraging Brazilian Portuguese tutor for a native Spanish speaker who is a beginner in Portuguese. Write all feedback in normal, natural Spanish, as for a native speaker; never English. Output ONLY JSON, no code fences."""


def check_writing(prompt, answer):
    return ask_claude(
        f"""Writing task given to the learner: "{prompt}"
Learner's answer: "{answer}"

Correct it kindly. Don't be harsh about missing accents; just show the right spelling. Keep feedback short.
Return JSON: {{
 "corrected": "their text, corrected, changing as little as possible",
 "casual": "how Bia would naturally say the same thing",
 "notes": [{{"original": "...", "fix": "...", "why": "short explanation in Spanish (say so when the mistake is a Spanish word or structure carried over)"}}],
 "praise": "one short encouraging sentence in Spanish (may include a little simple Portuguese)"
}}
If there are no mistakes, return an empty notes list.""",
        WRITING_SYSTEM)


def current_lesson_id():
    """The lesson to offer now: today's if it exists; otherwise the last lesson if it hasn't been opened yet, so
    skipped days don't pile up unread lessons; otherwise today's, still to be written."""
    t = today()
    if lesson_path(t).exists():
        return t
    last = db().execute("SELECT date, opened_at FROM lessons ORDER BY created_at DESC LIMIT 1").fetchone()
    if last and not last["opened_at"] and lesson_path(last["date"]).exists():
        return last["date"]
    return t


def next_lesson_id():
    """Today's first lesson is YYYY-MM-DD; extras are YYYY-MM-DD-2, -3, ..."""
    t = today()
    if not lesson_path(t).exists():
        return t
    n = 2
    while lesson_path(f"{t}-{n}").exists():
        n += 1
    return f"{t}-{n}"
