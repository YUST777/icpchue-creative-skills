---
name: icpc-lesson-video
description: Edit a recorded ICPC HUE training session (Google Meet or screen recording) into a clean 1080p MP4 with dead air cut, cleaned voice, blue ICPC HUE title cards, bilingual lower thirds, and a YouTube chapter list. Also for recuts, audio fixes, or chapter updates of an existing edit.
---

# ICPC HUE Lesson Video

Follow these steps in order. `EDIT` is the work folder for this one recording.

## Before you start

- `SKILL` = the absolute path of the folder that holds this `SKILL.md`. Start every shell command with `SKILL=/that/absolute/path` (set it again in each new shell).
- Windows: run every command inside WSL (Ubuntu). macOS and Linux: a normal terminal.
- Run commands with `bash` (not `sh`).
- Python: always run `~/.icpc-venv/bin/python` (made in Step 1). Never `pip install` into the system Python.

## Golden rules

1. **Never modify the source recording.** Link it, never move or re-encode it in place.
2. **Keep recordings and transcripts on this machine.** Use a cloud service (Colab, an online API) only if the user said yes in chat.
3. **Cut only what is listed in Step 4 as "cut".** When unsure, keep it.
4. **Chapter titles come from what the instructor actually teaches** at that time, checked in the transcript.

## Step 1. Setup (once per machine)

```bash
ffmpeg -hide_banner -encoders | grep -E "libx264|libvpx-vp9"   # both must be listed
node --version                                                  # must be v22 or newer
python3 -m venv ~/.icpc-venv            # skip if ~/.icpc-venv already exists
~/.icpc-venv/bin/pip install -q pillow numpy faster-whisper
```

Missing? Linux: `sudo apt install ffmpeg` and Node 22 from nodejs.org or `nvm install 22`. macOS: `brew install ffmpeg node@22`. The first graphics render downloads HyperFrames and a headless Chrome through `npx`; it needs internet once.

## Step 2. Collect inputs

| Input | Default |
|---|---|
| Recording file | required: ask |
| Session number and title | ask, or read from the agenda/outline; neither → number from the file name or user's message, title = the main topic in the transcript, both listed under questions in the handoff |
| Agenda / outline (optional) | used only as a hint for chapter names |
| Parts the user wants kept or removed | none |

## Step 3. Make the work folder

```bash
EDIT="$(dirname "/absolute/path/to/recording.mp4")/edit-session-NN"   # NN = two-digit session number
mkdir -p "$EDIT"/{out,audio,cards,lowers}
ln -s "/absolute/path/to/recording.mp4" "$EDIT/session_raw.mp4"
cp "$SKILL"/scripts/{plan.py,assemble.py,gen_overlays.py,verify_all.py,audio.sh} "$EDIT/"
for p in cards lowers; do cp -r "$SKILL/assets" "$SKILL"/scripts/{package.json,hyperframes.json,meta.json} "$EDIT/$p/"; done
cd "$EDIT"
```

Run every later command from `$EDIT`: start each new shell with `cd` to that absolute path.

## Step 4. Find framing, cuts and chapters

**4a. Framing.** Grab frames at 10%, 50% and 90%, and look at each:

```bash
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 session_raw.mp4)
for f in 0.1 0.5 0.9; do ffmpeg -nostdin -loglevel error -y -ss $(python3 -c "print($D*$f)") -i session_raw.mp4 -frames:v 1 frame_$f.png; done
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 session_raw.mp4
```

| What you see | `CROP` in `plan.py` |
|---|---|
| 1280×720 Meet, shared screen 960×540 at top-left with a 90 px bar above, participants on the right | `"crop=960:540:0:90"` (default) |
| Full-frame 16:9 screen recording, no tiles | `None` |
| Another layout | measure the screen-share rectangle in `frame_*.png`; `"crop=W:H:X:Y"` with W:H = 16:9 |

Check: the crop must contain the whole shared screen and no participant tiles in all three frames. If the layout changes during the recording, tell the user which times differ and use the crop that fits the longest part.

**4b. Transcript** (local):

```bash
ffmpeg -nostdin -loglevel error -y -i session_raw.mp4 -vn -ac 1 -ar 16000 -f f32le audio16k.raw
~/.icpc-venv/bin/python - <<'EOF'
import numpy as np
from faster_whisper import WhisperModel
a = np.fromfile("audio16k.raw", dtype=np.float32)
m = WhisperModel("medium", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, vad_filter=True)
with open("transcript.txt", "w") as f:
    for s in segs:
        f.write(f"{s.start:8.1f} {s.end:8.1f} {s.text.strip()}\n")
EOF
```

It takes about as long as the recording on a laptop CPU. Run it in the background and do 4c meanwhile.

**4c. Silences:**

```bash
ffmpeg -nostdin -i session_raw.mp4 -af silencedetect=noise=-35dB:d=7.5 -f null - 2>&1 | grep silence_ > silences.txt
```

**4d. Decide.** Use `transcript.txt` and `silences.txt`:

| Moment | Action |
|---|---|
| Before the instructor starts teaching (waiting, "can you hear me", setup) | `TRIM_START` = first teaching second |
| After the lesson ends (goodbyes, admin chat) | `END` = last teaching second |
| Silence > 7.5 s with nothing changing on screen | cut |
| Mic checks, "can you see my screen", connection problems, instructor repeating after a glitch | cut |
| Silence while students solve a problem the instructor gave | **keep** |
| Student questions about the lesson and their answers | **keep** |
| Anything else you are not sure about | **keep**, and list it in the handoff |

A cut range may contain no transcript line about the lesson. If a problem span (dropout, mic check) has lesson lines inside it, cut only the parts between those lines, each part as its own `(start, end)`.

Every cut `(start, end)` must not split speech: neither `start` nor `end` may fall between a transcript line's start and end times in `transcript.txt`. Move it to the nearest gap between lines.

Chapters: one per real topic change in the transcript (usually 3–8). For each write `en` (≤ 32 characters, the topic in the instructor's words), `ar` (Modern Standard Arabic translation of `en`, ≤ 28 characters), `sub` (3 keywords with ` · `), `start` (second in the source where the topic starts).

**4e. Write `plan.py`.** Fill `SESSION_EYEBROW` (`"ICPC HUE 2027 · Session #6"`, session number without a leading zero), `SESSION_TITLE_LINES` (1–2 short lines), `CROP`, `TRIM_START`, `END`, `CUTS` as `(start, end)` pairs, and `PARTS`. Rules: the first part's `start` = `TRIM_START`; starts strictly increasing; every start inside `TRIM_START..END` and not inside a cut. Worked example: [example-plan.py](./references/example-plan.py).

```bash
~/.icpc-venv/bin/python plan.py
```

It prints the final length and each chapter's YouTube time. Required: final length shorter than the recording, and every chapter at least 60 s after the previous one. Otherwise fix `PARTS`/`CUTS` and rerun.

## Step 5. Graphics and audio

```bash
~/.icpc-venv/bin/python gen_overlays.py
npm --prefix cards run render -- --output ../out/cards.mp4 --fps 30
npm --prefix lowers run render -- --format webm --output ../out/lowers.webm --fps 30
bash audio.sh session_raw.mp4 audio
```

Each render takes about 5 minutes. Ignore `HyperFrames skills out of date` messages. `audio.sh` must end with `AUDIO_DONE`. Look at one frame of the cards before going on:

```bash
ffmpeg -nostdin -loglevel error -y -ss 11.5 -i out/cards.mp4 -frames:v 1 check_card.png   # first part card
```

Check `check_card.png`: Arabic letters joined (not separated), no text cut off. If text is cut off, shorten that title in `plan.py` and rerun this step.

## Step 6. Preview one part, then render

```bash
~/.icpc-venv/bin/python assemble.py --only-part 1      # out/review_part1.mp4
```

```bash
ffmpeg -nostdin -loglevel error -y -ss 30 -i out/review_part1.mp4 -frames:v 1 check_part1.png
```

Open `check_part1.png`: the shared screen fills the frame, code is readable, no participant tiles or black bars. Otherwise fix `CROP`, `rm -rf out/work`, rerun. Then:

```bash
~/.icpc-venv/bin/python assemble.py                    # out/session_final.mp4 + out/chapters.txt
~/.icpc-venv/bin/python verify_all.py
```

Changed `plan.py` (crop, cuts, titles) after a render? Run `rm -rf out/work` before `assemble.py`, or old pieces get reused.

## Step 7. Check

`verify_all.py` must end with `DECODE AUDIT: PASS`. Then:

- [ ] A/V drift reported below 0.05 s.
- [ ] Open the images in `verification/`: agenda, every title card, every lower third, ending. Text readable, Arabic joined, nothing over code.
- [ ] Every chapter time lands on its title card. Run the command below, then open each `chapter_*.png`: it must show the card with that chapter's name ("Overview" shows the agenda).

```bash
while read -r t name; do ffmpeg -nostdin -loglevel error -y -ss $(echo "$t" | awk -F: '{s=0; for(i=1;i<=NF;i++) s=s*60+$i; print s+1.5}') -i out/session_final.mp4 -frames:v 1 "verification/chapter_${t//:/-}.png"; done < out/chapters.txt
```
- [ ] No private chat, other participant names, notifications or unrelated desktop visible. If any is visible, list the timestamps.

## Step 8. Hand over

Send `out/session_final.mp4` and the text of `out/chapters.txt` (paste it into the message, ready for the YouTube description). Then, in short lines:
1. Final length, and minutes removed.
2. Moments kept because unsure (with times), or "none".
3. Privacy items still visible (with times), or "none".

## Revision jobs

| Request | Do |
|---|---|
| Rename a chapter | edit `PARTS` in `plan.py`, rerun Step 5 (graphics only, skip `audio.sh`), `rm -rf out/work`, Step 6 |
| Add/remove a cut | edit `CUTS`, `rm -rf out/work`, Step 6 |
| Audio only | rerun `audio.sh`, `rm -rf out/work`, Step 6 |
| Chapter list only | `~/.icpc-venv/bin/python plan.py`, or read `out/chapters.txt` after Step 6 |

References: [rendering.md](./references/rendering.md) (tool details), [design-system.md](./references/design-system.md) (colors, fonts, motion), [visual-examples.png](./references/visual-examples.png). [transcribe_colab.py](./scripts/transcribe_colab.py) is the cloud alternative to 4b, only with the user's OK.
