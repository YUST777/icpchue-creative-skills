---
name: icpc-session-deck
description: Build or revise an editable ICPC HUE training PowerPoint (.pptx) from the instructor's outline, code, whiteboard photos, voice notes and contest problems, in the Season 2026/2027 navy, cool-white and yellow style. Use for any ICPC HUE session slides, slide fixes, or click-by-click animations.
---

# ICPC HUE Session PowerPoint

Follow these steps in order. Do not skip a step. Do not invent content.

## Before you start

- `SKILL` = the absolute path of the folder that holds this `SKILL.md`. Start every shell command with `SKILL=/that/absolute/path` (set it again in each new shell).
- Windows: every command runs inside WSL (Ubuntu), set up once by `icpc-setup`. Agent shell already in Ubuntu (`uname -r` contains `microsoft`) → run commands as written. Agent shell is PowerShell, cmd or Git Bash → write each command block to a file and run it with `wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh"` (Git Bash: prefix `MSYS_NO_PATHCONV=1`). Paths must be the Ubuntu form: `C:\Users\me\a.mp4` = `/mnt/c/Users/me/a.mp4`. Details: [WINDOWS.md](../../docs/WINDOWS.md). macOS and Linux: a normal terminal.
- Run commands with `bash` (not `sh`).
- Python: always run `~/.icpc-venv/bin/python` (made in Step 1). Never `pip install` into the system Python.

## Golden rules

1. **Only the instructor's material goes on slides.** Use the instructor's topics, order, examples, numbers, indexing and code. Never add a topic, example, problem or explanation that is not in the material.
2. **Missing or unreadable detail = ask, do not guess.** Put the question in your final message. Build the rest.
3. **Code is copied exactly.** Same variable names, same comments. Only remove `#include`, `using namespace`, template boilerplate and `main()` scaffolding when the instructor did not ask to show them.
4. **Answers to audience questions go in speaker notes** (`s.addNotes(...)`), never on the slide, unless the instructor asks for a reveal.
5. **One problem = at most 6 slides.** Statement, idea, steps, code. Merge thin slides.

## Step 1. Setup (once per machine)

```bash
npm --prefix "$SKILL/scripts" install
command -v libreoffice || command -v soffice   # one must print a path
command -v pdftoppm
python3 -m venv ~/.icpc-venv            # skip if ~/.icpc-venv already exists
~/.icpc-venv/bin/pip install -q pillow
```

Install the slide font **Noto Sans** (bundled in `$SKILL/assets/fonts/`), or slides render in a fallback font:

```bash
# Linux
mkdir -p ~/.local/share/fonts && cp "$SKILL"/assets/fonts/*.ttf ~/.local/share/fonts/ && fc-cache -f
# macOS
cp "$SKILL"/assets/fonts/*.ttf ~/Library/Fonts/
# Windows: the command above runs in Ubuntu; also right-click each .ttf in assets/fonts -> Install, so PowerPoint on Windows shows the font
```

The instructor's PC needs Noto Sans too. If it is missing there, send the two `.ttf` files with the deck.

Missing tool? Linux: `sudo apt install libreoffice poppler-utils `. macOS: `brew install --cask libreoffice && brew install poppler `. Node.js 18+ is required.

## Step 2. Collect inputs

You need all of these. If one is missing, ask once in a single message, listing everything missing:

| Input | Example |
|---|---|
| Session number and level | Session 06, Level 0 |
| Session title | Time Complexity & Ad-hoc |
| Materials folder | outline, `.cpp` files, whiteboard photos, voice notes, problem links |
| Output folder | default `./out` |

Output file name, always: `ICPC-HUE-Session-NN-Topic-Words.pptx` (two-digit session number, title words joined by `-`, no `&`). Example: `ICPC-HUE-Session-06-Time-Complexity-Adhoc.pptx`.

Voice notes: transcribe on this machine, never upload them. One-time: `~/.icpc-venv/bin/pip install -q faster-whisper numpy`. Then, per file:

```bash
ffmpeg -nostdin -loglevel error -y -i note.ogg -ac 1 -ar 16000 -f f32le note.raw
~/.icpc-venv/bin/python -c "
import numpy as np; from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
print(' '.join(s.text for s in m.transcribe(np.fromfile('note.raw', dtype=np.float32), vad_filter=True)[0]))" > note.txt
```

## Step 3. Write the slide plan

Make `slide-plan.md` in the work folder. One line per slide, in the instructor's order:

```
01 cover        | Session 06 · Level 0 | Time Complexity & Ad-hoc
02 agenda       | items from the outline, same order
03 divider      | 00 Topic A
04 concept      | <title> | source: outline line 3 + code a.cpp lines 5-20
05 reveal       | <title> | steps: 3 clicks, from whiteboard photo 2
06 question     | What is the output? | answer in notes
..
NN closing
```

Map each piece of material to a slide type with this table:

| Material | Slide type | Helper |
|---|---|---|
| Outline topic heading | divider | `divider(section, "00", title, sub)` |
| Explanation + code | concept: code left, notes right | `code()` + `rows()` |
| Explanation, no code in the material | concept: the outline's words as numbered rows only | `rows()` |
| Array / prefix sum / diff array drawing | cells, one row per state | `cells(..., { hi: [i] })` |
| Step-by-step drawing | reveal, one click per step | `anim()` + `s.step = n` |
| Right vs wrong approach | compare | `compare()` |
| Function list / complexity list | table | `table()` |
| "What is the output?" | question, answer in notes | `code()` + `s.addNotes()` |
| Problem statement screenshot from the instructor | statement image on its own slide, as large as the safe box allows (keep aspect ratio); the example input/output goes on the next slide. Statement and example in one image → crop it into two images just above the "Example" heading | `s.addImage({ path, x, y, w, h })` |
| Problem given only as a link | problem name + link as text, no statement image; ask the user for a screenshot in the handoff | `s.addText()` |

Every slide line must name its source in the material. A slide with no source is deleted.

Text on slides: the outline's own words, shortened. A formula or explanation not written in the material is not added; the instructor explains it live.

Long code: at most 18 lines per slide at `size: 14`. More lines → split at the instructor's own `// step` comments or between functions, `· part 1 of 2` in the title.

No session title or level given and the user does not answer: title = the outline's first topic line; level = `"?"`; list both under questions in the handoff.

## Step 4. Write the generator

```bash
mkdir -p work && cp "$SKILL/scripts/new-deck.js" work/session-NN.js
```

Fill in `session-NN.js` from `slide-plan.md`. The starter already shows the cover, agenda, divider, concept, reveal, question and closing patterns. For more patterns copy from:

- `$SKILL/references/example-session-04.js`: strings and functions, tables, compare cards, cells.
- `$SKILL/references/example-session-05.js`: game slides, prefix sum and difference array reveals, problem screenshots.

Layout numbers, colors and every helper's arguments: [design-system.md](./references/design-system.md). Stay inside the safe box `x 0.60–12.73 in`, `y 2.40–7.00 in`.

Style rules:
- Slide with only a code card (plus side notes) → `frame("DARK", ...)` and `code(..., { fill: C.CARD2 })`. Slide with cells, a table, a screenshot or a diagram (even with some code) → `frame("LIGHT", ...)`. Dividers, cover and closing are navy automatically.
- Agenda `rows()` gap: `Math.min(1.0, 4.2 / items.length)`.
- Yellow (`C.YEL`) only for the one thing to look at: the active cell, the key code line (`!` prefix).
- Language: slides are in English. Use Arabic only where the instructor's material itself is Arabic text; then add `rtlMode: true, align: "right"` to that text box. Code, indices and URLs stay left-to-right.
- Cover `foot`: always `"Season 2027"`, as in the starter.
- Cover `lines`: at most 2 lines. If any line is longer than 16 characters, add `size: 50`.

## Step 5. Build

```bash
SKILL="$SKILL" node work/session-NN.js out/ICPC-HUE-Session-NN-Topic.pptx
```

It must print `wrote ...`. Any error: fix the generator and run again.

## Step 6. Check every slide

```bash
bash "$SKILL/scripts/render_preview.sh" out/ICPC-HUE-Session-NN-Topic.pptx out/preview-NN
```

It must print `Rendered N slides`. Ignore `javaldx` and `libpng warning: iCCP` lines.

Open `out/preview-NN/contact_sheet.png`, then open each `slide-*.png` that has code or small text. Fix and rebuild until all are true:

- [ ] No blank or near-empty slide.
- [ ] No code line cut off or wrapped. Long code: lower `size` (min 11) or split the slide.
- [ ] No text overlapping another element or leaving the slide.
- [ ] Screenshots readable at full-slide view.
- [ ] Arabic reads right-to-left; Latin names and numbers in Arabic lines in the right place.
- [ ] Slide order matches `slide-plan.md` and the instructor's outline.
- [ ] Every output in notes is verified: compile and run the instructor's code when code is given: `g++ -std=c++17 -O2 x.cpp -o x && ./x < input.txt`, and compare with the notes.

The preview cannot play animations. Say so in the handoff.

## Step 7. Hand over

Send the `.pptx`. In the message, write exactly three short parts:
1. Slide count and section list.
2. Questions for the instructor (unclear or missing material). Write "none" if none.
3. "Animations were not played back; check them in PowerPoint slideshow mode."

## Revising an existing deck

1. Use the generator `.js` if it exists. Change only the slides the user named, rebuild, rerun Step 6.
2. Only a `.pptx` exists and the change is text only: `~/.icpc-venv/bin/pip install -q python-pptx`, change that text with `python-pptx`, save as a new file name. Change is layout or new slides: ask the user for the generator `.js`; without it, rebuild the whole deck from the material with Steps 3–6.
3. Never reorder or restyle slides the user did not mention.
