# Lecciones de portugués

Este es un pequeño proyecto que hice para ayudar a aprender un idioma nuevo. Te da una lección nueva cada día,
usando la conversación para enseñarte el idioma en el contexto de cómo se usa de verdad, junto con elementos
culturales clave que son contexto compartido importante entre quienes hablan el idioma. Practicas tanto la
lectura como la comprensión auditiva, con la traducción al español a mano para que avances por la lección,
lo que mantiene la carga cognitiva manejable para el uso diario. Puedes hacer clic en cualquier palabra o
resaltar cualquier frase para ver su significado y el contexto que necesites.

La app, *Português do dia*, es para un principiante que aprende portugués de Brasil, tal como se habla en Río
de Janeiro, desde el español. Aprovecha lo que ya sabes del español: te señala los falsos amigos y lo que
funciona distinto de un idioma a otro.

**Cómo funciona, en resumen:** cada mañana, una tarea en segundo plano en tu Mac le pide a Claude que escriba
la lección del día como datos estructurados, a partir de las palabras que has marcado como desconocidas y del
nivel en el que estás leyendo. Un modelo de voz local y de código abierto lee cada línea en voz alta, y la
lección se abre como una pequeña página web en tu propio ordenador. Tus palabras y tu progreso se quedan en tu
Mac. Para instalarla, mira [Instalación](#instalación) más abajo; hay más sobre
[cómo funciona](#cómo-funciona) más adelante.

También hice una app parecida para aprender **español**, centrada en el dialecto argentino:
[spanish-lessons](https://github.com/laurenball/spanish-lessons), y otra para principiantes de **chino**:
[chinese-lessons](https://github.com/laurenball/chinese-lessons).

La app de español también tiene dos ediciones de ciudad: una [edición Miami](https://github.com/laurenball/spanish-lessons-miami),
para un principiante que acaba de mudarse a Miami, y una
[edición Nueva York](https://github.com/laurenball/spanish-lessons-nyc), para un estudiante de nivel intermedio
que acaba de mudarse a Nueva York.

---

## Instalación

Necesitas un Mac y una suscripción a Claude (Pro o Max). Las lecciones las escribe Claude a través de Claude
Code, la app de Anthropic para usar Claude en tu ordenador, así que funcionan con la suscripción que ya tienes,
sin nada extra que pagar. Cada lección usa un poco del uso de tu plan.

Tarda unos 10 minutos. El paso 2 configura Claude Code; el instalador del paso 3 se encarga de todo lo demás, y
pregunta antes de instalar nada.

1. Abre la **Terminal** (⌘ Espacio, y luego escribe *Terminal*).
2. Instala Claude Code e inicia sesión. Sáltate este paso si ya usas Claude Code.
   - Pega esto y pulsa Intro:

     ```
     curl -fsSL https://claude.ai/install.sh | bash
     ```

   - Luego abre Claude Code:

     ```
     ~/.local/bin/claude
     ```

     Sigue los pasos para iniciar sesión con tu cuenta de Claude. Cuando llegues al chat, escribe `/exit` y
     pulsa Intro.
3. Instala la app. Pega esto y pulsa Intro:

   ```
   curl -fsSL https://raw.githubusercontent.com/laurenball/portugues-lecciones/main/get.sh | bash
   ```

4. Responde a las preguntas del instalador. Según lo que ya tengas en tu Mac, puede:
   - instalar Homebrew, la herramienta estándar para instalar software en un Mac. Te pide la contraseña del
     Mac, así que necesitas ser administrador. La contraseña no se ve mientras la escribes.
   - ofrecerte descargar Kokoro (unos 1,5 GB), un modelo de voz gratuito y de código abierto que funciona en
     tu Mac. Suena más natural que las voces del Mac, aunque no es perfecto. Se recomienda; si lo saltas, la
     app usa las voces del Mac, y puedes añadir Kokoro más tarde volviendo a ejecutar el instalador.
5. Tu página de lecciones se abre en **http://localhost:8644**. Guárdala en marcadores. La primera lección
   tarda uno o dos minutos en escribirse.

A partir de entonces, un aviso te ofrece la lección de cada día a las 7:00, o cuando vuelvas a usar el Mac si
estaba apagado o en reposo. También puedes abrir el marcador directamente.

**Conviene saber**

- La app se instala en una carpeta llamada `portugues-lecciones` en tu carpeta de inicio. Tus palabras, tu
  progreso y tus lecciones se guardan ahí, en tu Mac.
- Para actualizar a la última versión, o para reintentar si algo salió mal, vuelve a ejecutar la línea del
  paso 3. Tu progreso se conserva.
- Para desinstalarla, ejecuta `~/portugues-lecciones/uninstall.sh`, que detiene los avisos y la página de
  lecciones. Después puedes borrar la carpeta. El modelo de voz Kokoro se guarda aparte, en
  `~/.cache/huggingface`.

---

## Una lección

### El aviso de la mañana

El aviso aparece a las 7:00 si el Mac está encendido. Si a esa hora está apagado o en reposo, aparece en
menos de media hora desde que empiezas a usarlo, a cualquier hora hasta las 22:00. Te pregunta si quieres
abrir la lección ahora, más tarde (vuelve a preguntar dentro de dos horas) o hoy no. Cuando ya has abierto la
lección del día, deja de preguntar.

Si no abriste la última lección, al día siguiente no se escribe una nueva: el aviso te vuelve a ofrecer
esa, así no se te acumulan lecciones sin leer.

<img src="docs/screenshots/reminder.png" width="420" alt="El aviso de la mañana: «Bom dia! La conversación de hoy está lista: «Valeu, Bia!» ¿Empezamos?», con los botones Hoy no, Más tarde y Bora! Vamos">

### La conversación

Cada lección es una escena corta de una historia que continúa, ambientada en Río. Alex acaba de mudarse allí
y es principiante, como tú. Bia, de 27 años, es carioca y trabaja en un café-librería de Botafogo; habla con
naturalidad, pero se lo explica todo a Alex con paciencia. Dona Cida, la vecina, lleva la juguería de la
esquina (suco, açaí, pão de queijo) y siempre tiene un dicho a mano. La historia sigue de un día para otro,
con escenas de la vida cotidiana: la padaria, la playa, el metrô y el ônibus, la feria, el tiempo, WhatsApp.

<img src="docs/screenshots/lesson.png" width="720" alt="El comienzo de una lección: fecha, título, escena con su traducción, los botones Español, Ouvir tudo y Lento, y la primera línea con su traducción">

- 🔊 Cada línea se puede escuchar en voz alta, o la conversación entera de una vez, con un botón de pausa.
  🐢 **Lento** la reproduce al 75 %.
- **Español** muestra la traducción debajo de cada línea, y **literal** da una versión palabra por palabra.

### Toca una palabra o selecciona una frase

Haz clic en cualquier palabra que no conozcas y se resalta y se explica en el contexto de esa oración, con su
registro (neutro, coloquial, gíria) y su forma de diccionario. Las notas señalan los falsos amigos
(*esquisito*, *polvo*, *borracha*…) y lo que funciona distinto que en español. Selecciona varias palabras para
preguntar por una frase entera. Todo lo que marcas se guarda y vuelve en lecciones posteriores hasta que lo
marques como aprendido.

<img src="docs/screenshots/word.png" width="640" alt="La palabra «capa» resaltada, con una ventana que explica su significado y avisa de que es un falso amigo parcial">

### Expressão do dia

Una expresión cotidiana de Brasil que aparece en el diálogo, con su significado, otro ejemplo y cuándo se usa.

<img src="docs/screenshots/expressao.png" width="720" alt="Expressão do dia: «Valeu!» con su significado, un ejemplo y cuándo se usa">

### Gramática y preguntas

Una nota breve de gramática sobre una estructura de la conversación del día, comparada con el español, y dos
preguntas de comprensión.

<img src="docs/screenshots/grammar-questions.png" width="720" alt="Una nota de gramática sobre las contracciones no, na, do y da comparadas con el español, seguida de dos preguntas de comprensión">

### Escreva um pouquinho

Una pequeña tarea ligada a la historia. Recibes la frase corregida, cómo lo diría Bia de manera natural, y una
breve explicación de cada cambio.

<img src="docs/screenshots/writing.png" width="720" alt="La tarea de escritura: preguntar el precio de un libro y decir cómo vas a pagar, con palabras de ayuda">

### Tus palabras y la próxima lección

*Minhas palavras* reúne todo lo que has marcado, con la oración donde lo encontraste, y se exporta a Anki. Las
palabras que estás practicando vuelven en lecciones nuevas después de 1, 2, 4, 7, 14 y 30 días.

### El nivel avanza contigo

Los niveles van de A1 a B2. Al final de cada lección puedes valorarla: 😓 muy difícil, 👍 justo o 😴 muy fácil.
En las primeras semanas tus valoraciones encuentran rápido el nivel adecuado. Después sube despacio, a lo largo
de meses, cuando tus valoraciones, tus palabras marcadas, tus respuestas y tu escritura muestran que estás
listo, y baja un paso si las lecciones se vuelven demasiado difíciles. El nivel actual aparece junto a la
fecha.

**Mais uma conversa** escribe otra lección cuando quieras.

---

## Cómo funciona

```mermaid
flowchart LR
  J["launchd, cada 30 min<br/>check.py"] -->|"por la mañana, sin lección aún"| G["core.generate()"]
  G -->|"prompt: la historia hasta ahora, palabras para repasar,<br/>dificultad, lo que ya se enseñó"| C["claude -p<br/>(sin herramientas)"]
  C -->|"lección en JSON"| G
  G -->|"cada línea"| T["tts/speak.py<br/>(Kokoro, local)"]
  T -->|"un WAV por línea"| D[("data/<br/>SQLite + lecciones + audio")]
  G --> D
  J -->|"aviso"| U(("tú"))
  U -->|"navegador"| S["server.py<br/>localhost:8644"]
  S --> D
  S -->|"explicar una palabra, corregir la escritura"| C
```

- **Las lecciones son datos estructurados.** Claude devuelve un objeto JSON por lección: las líneas (con su
  traducción al español y una versión literal), un glosario con etiquetas de registro, la expressão do dia,
  una nota de gramática, preguntas, una tarea de escritura y un resumen actualizado de la historia. La app
  registra qué expresiones y temas de gramática ya se enseñaron, para que la siguiente lección elija otros
  nuevos. La lectura tolera bloques de código y texto suelto, y la generación se reintenta una vez.
- **Repaso espaciado a partir de tus clics.** Una palabra marcada vuelve a tocar después de 1, 2, 4, 7, 14 y
  luego 30 días, y se integra cada vez en una escena nueva, hasta que la marques como aprendida.
- **Un nivel que se mueve.** `LEVELS` en `app/core.py` es la escalera y `update_level()` las reglas para
  moverse por ella; la última valoración y la proporción de palabras marcadas recientemente también ajustan
  cada lección.
- **Una historia que continúa.** Cada lección reescribe un breve resumen de la historia (120 palabras como
  máximo), que mantiene coherentes a los personajes y la trama sin reenviar a Claude las lecciones antiguas.
- **Pequeña y local.** La app usa solo la biblioteca estándar de Python y una única página HTML. Tus palabras,
  tu progreso, tus lecciones y el audio están en `data/` (SQLite y JSON) en tu Mac. Solo las peticiones de
  lecciones van a Claude.
- **Claude funciona sin herramientas** (`--tools ""`): solo puede devolver texto, y no puede leer ni cambiar
  tus archivos.
- **El audio se hace con la lección**, antes de que aparezca, para que esté listo al abrirla. Cualquier línea
  sin audio usa la voz del navegador.

| Archivo | Qué hace |
|---|---|
| `app/core.py` | Ajustes, base de datos, el prompt de la lección, la llamada a Claude, el espaciado del repaso, la dificultad, el audio |
| `app/server.py` | El servidor web local: la lección, marcar palabras, explicaciones, correcciones de escritura, archivos de audio |
| `app/check.py` | La comprobación en segundo plano cada media hora: escribe la lección de la mañana y muestra el aviso |
| `app/static/index.html` | Toda la página, en un solo archivo |
| `tts/speak.py` | Convierte las líneas en audio con Kokoro |
| `get.sh` | La instalación en una línea: descarga o actualiza la app y luego ejecuta `setup.sh` |
| `setup.sh`, `install.sh`, `uninstall.sh` | La configuración, y activar y desactivar las tareas en segundo plano |

---

## Más detalles

### Claude

Las lecciones las escribe Claude a través de Claude Code, con tu suscripción a Claude (Pro o Max): ejecuta
`claude` una vez e inicia sesión. Cada lección, explicación y corrección cuenta para el uso de tu plan, sin
coste extra. Claude Code también puede funcionar con una clave de API, pero eso se cobra por cada petición, así
que no se recomienda para el uso diario.

`lesson_model` (vacío significa el modelo predeterminado de tu Claude Code) y `quick_model` (para explicar
palabras) se configuran en `config.json`. Para usar otro proveedor de modelos, sustituye `ask_claude()` en
`app/core.py`, el único lugar donde la app llama a un modelo.

### Voz

Cambia `"voice"` en `config.json` y vuelve a ejecutar `./setup.sh`.

| `voice` | Qué es | Instalación |
|---|---|---|
| `"kokoro"` (predeterminado) | [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), un modelo de voz de código abierto (Apache 2.0) que funciona en tu Mac, sin conexión y gratis. Alex y Bia tienen cada uno su voz; Dona Cida usa la de Bia, un poco más despacio (Kokoro tiene una sola voz femenina brasileña). | La instala `setup.sh` en `tts/.venv` |
| `"mac"` | Las voces del Mac. Mejor si descargas una voz portuguesa (Brasil) *mejorada* o *premium*: Ajustes del Sistema → Accesibilidad → Contenido leído → ⓘ junto a Voz del sistema. | Ninguna |
| `"none"` | Sin audio para las líneas. | Ninguna |

La voz y la velocidad de cada personaje están en `kokoro_voices` (mira la
[lista de voces](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) de Kokoro). Las palabras sueltas en
las que haces clic siempre usan la voz del Mac, para que suenen al instante. Para usar otro motor, sustituye
`tts/speak.py`: lee `{"voices", "default", "lines": [{"speaker", "text"}]}` como JSON y escribe un archivo WAV
por línea.

### Adaptarla

Para aprender otro idioma, o portugués con otros personajes, otra ciudad u otro nivel, haz un fork del repo y
cambia:

1. `LESSON_SYSTEM` en `app/core.py`: los personajes y el lugar, en lenguaje sencillo, y `LEVELS` para la
   escalera de niveles. `LESSON_SHAPE` es el JSON que devuelve cada lección, si quieres otras secciones.
2. Los textos de `app/static/index.html` y el aviso de `app/check.py`.
3. `kokoro_lang` y `kokoro_voices` en `app/core.py` (Kokoro tiene inglés, español, francés, hindi, italiano,
   japonés, portugués de Brasil y mandarín).
4. `port`, el nombre de la base de datos y los nombres de las tareas en segundo plano (`com.portugues.*`) en
   `install.sh` y `uninstall.sh`, si quieres usarla junto a esta.

### Pruebas

```sh
python3 -m unittest discover -s tests -v
```

Las pruebas cubren la lectura de la respuesta de Claude, la normalización de palabras, el espaciado del
repaso, la medida de dificultad, los ajustes y el cambio de voz. Se ejecutan en cada push con GitHub Actions
(Python 3.10–3.13).

## Licencia

MIT. Kokoro es Apache 2.0.
