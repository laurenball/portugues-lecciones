# Português do dia

A short daily Brazilian Portuguese conversation for a beginner, set in Rio de Janeiro, taught from Spanish:
translations, meanings, grammar notes, questions and feedback are all in Spanish, written as for a native speaker.
Built from the Español del día app (../Espanol), with lessons rewritten for a beginner.

**Page:** http://localhost:8644 (bookmark it)

**Characters:** Alex (just moved to Rio, a beginner like you) · Bia (27, carioca, works at a
café-bookshop in Botafogo) · Dona Cida (the neighbour who runs the corner juice bar).
To change them or the setting, edit `LESSON_SYSTEM` in `app/core.py`.

## How it works
- From **7:00**, a background job makes the day's conversation and shows a reminder:
  **Vamos!** opens it · **Mais tarde** asks again in 2 h · **Hoje não** stays quiet until tomorrow.
- Spanish translations are shown by default; hide them with **Español** when you want a challenge.
- Notes point out where Portuguese differs from Spanish, and flag false friends (*esquisito*, *polvo*, *borracha*…).
- **Tap a word** you don't know to mark it and see its meaning. **Select several words** to ask about a phrase.
- Words you mark come back in later conversations until you mark them **Aprendida** in *Minhas palavras*.
- **The level moves with you, slowly.** Lessons climb a ladder (A1, A1+, A2, A2+, B1, B1+, B2), with longer conversations and new grammar and vocabulary at each
  step. It starts at A1+ (`start_level` in `config.json`), and it's deliberately slow, because a lesson
  that's too hard is worse than one that's a bit easy.
  
  - **Rate each lesson** at the bottom: 😓 too hard, 👍 just right or 😴 too easy. This is the main signal.
    How many words you mark only shows that a lesson fits your level, so on its own it never moves you up.
  - **First 3 weeks** (finding your level): two "too easy" out of three lessons moves up a step; one "too hard"
    moves down a step straight away.
  - **After that, a step takes months.** Moving up needs all of these: 2 months (2½–4 at higher levels) at the level and at least 30
    lessons worked through; across the last 15, under 6% of words marked, quiz answers at least 85% right, no
    "too hard" rating, and (if you did the writing) on average no more than 1.5 corrections. Skimmed lessons
    don't count.
  - **Stepping down is quick:** two "too hard" ratings in five lessons, or over 20% of words marked across 5.
  - Within a level, each lesson is also fine-tuned to your last rating and the words you marked recently. The
    current level is shown next to the date. The rules are `LEVELS` and `update_level()` in `app/core.py`.
- Each lesson has an **Expressão do dia**, a short grammar note, 2 questions and a tiny writing task.
- **🥤 Mais uma conversa** makes another one whenever you want.
- *Minhas palavras* → **Exportar para Anki** gives you a CSV.

## Settings: `config.json` (create it to override)
```json
{ "morning_hour": 7, "quiet_hour": 22, "snooze_minutes": 120, "start_level": "A1+" }
```

## Files
- `data/portugues.db`: your words, marks, writing and progress (SQLite)
- `data/lessons/*.json`: every conversation
- `./install.sh` / `./uninstall.sh`: turn the background jobs on or off
- Lessons are written by Claude Code (`claude -p`) on your subscription.
- **Audio** comes from [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an open-source voice model
  (Apache 2.0) that runs on this Mac, offline. Each line is made into `data/audio/<lesson>/<line>.wav`
  while the lesson is being written. Alex = `pm_alex`; Bia = `pf_dora`; Dona Cida = `pf_dora`, a little slower
  (Kokoro has one Brazilian female voice). Voices are set in `make_audio()` in `app/core.py`.
  - Kokoro is shared with the public apps: it lives in `../spanish-lessons/tts/` (set up by
    `../spanish-lessons/tts/setup.sh`); the model is cached in `~/.cache/huggingface`.
  - Any line without an audio file falls back to the Mac's voice. The pause/stop bar at the bottom works for both.
  - Without that shared install, lessons simply use the Mac's voice.
