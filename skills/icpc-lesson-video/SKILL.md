---
name: icpc-lesson-video
description: >-
  Edit a recorded ICPC HUE training session (Google Meet / screen recording) into
  a finished 1080p YouTube master: crop out Meet sidebars and black bars, remove
  dead air and tech glitches, add blue HyperFrames overview/chapter cards and
  transparent Arabic/English lower thirds, master the voice to -16 LUFS, output
  YouTube H:MM:SS chapters, and run a full QA audit. Use for "edit this session
  video", "cut dead air", "add chapters and transitions", or "clean session audio".
---

# ICPC HUE Full Lesson Video Editor

Raw 2+ hour Google Meet recording in → cropped 1080p, voice-mastered, chaptered YouTube MP4 out. Proven on Session #3 (C++), Session #4 (Strings & Functions), and Session #5 (Ad-Hoc: 2:29:26 raw → 2:17:26.80 final, `0.000s` A/V drift, `0` decode errors).

> **Core Architecture Rule:** Never render the whole lecture through HyperFrames (browser capture would take hours). HyperFrames renders **only the short motion graphics** (~1 min total: `out/cards.mp4` + `out/lowers.webm`). `ffmpeg` handles cropping, chunked parallel encoding, broadcast voice DSP, and lossless assembly.

> **Visual Target:** Inspect [references/visual-examples.png](./references/visual-examples.png) before starting. Every finished master must match that exact zero-Meet-UI crop, clean overview slide, bilingual cards, and lower-third placement.

## Workflow Graph

```mermaid
flowchart TB
    A[Raw Google Meet MP4] --> B[1. Inspect Frame &amp; Crop<br/>crop=960:540:0:90 -&gt; 1920x1080]
    A --> C[2. Transcribe + Silencedetect<br/>Whisper Colab · pauses &gt; 7.5s]
    B --> D[3. Author plan.py<br/>SESSION_EYEBROW · TITLE · CUTS · PARTS]
    C --> D
    D --> E[4A. HyperFrames Overlays<br/>cards.mp4 + transparent lowers.webm]
    A --> F[4B. Broadcast Voice DSP<br/>audio.sh -&gt; 2-pass -16 LUFS clean.wav]
    E --> G[5. Review Part 1<br/>assemble.py --only-part 1]
    F --> G
    G -->|Approve framing &amp; titles| H[6. Full Chunked Render<br/>assemble.py -&gt; 1080p MP4 + H:MM:SS chapters.txt]
    H --> I[7. Mandatory QA Audit<br/>verify_all.py: 0.000s drift · 5-slice LUFS · 0 errors · contact sheets]
```

## Prerequisites

- `ffmpeg` & `ffprobe` (with `libx264`, `libvpx-vp9`, `aac`)
- Python 3.10+ with `Pillow` (for `verify_all.py` contact sheets)
- Node.js 18+ (`npx hyperframes`) — Linux note: ensure `chmod 700 ~/.cache` so HyperFrames' browser cache check passes.

## Step-by-Step Procedure

### 1. Create a Fresh Workspace per Video
Never modify the original recording; symlink it into a dedicated folder:
```bash
K=skills/icpc-lesson-video
W=vids/sessionXX_topic
mkdir -p "$W" "$W/out" "$W/audio"
ln -s /abs/path/to/recording.mp4 "$W/session_raw.mp4"
cp "$K/scripts/"*.py "$K/scripts/audio.sh" "$W/"
for p in cards lowers; do
  mkdir -p "$W/$p"
  cp -r "$K/assets" "$K/scripts/package.json" "$K/scripts/hyperframes.json" "$K/scripts/meta.json" "$W/$p/"
  cp "$K/references/design-system.md" "$W/$p/DESIGN.md"
done
```

### 2. Verify Screen-Share Crop (Critical for Google Meet)
Extract 2 sample frames (e.g. `t=300s`, `t=1800s`):
```bash
ffmpeg -ss 300 -i session_raw.mp4 -vframes 1 /tmp/check_raw.png
```
- Standard Google Meet 1280×720 recording with a right participant box places the 16:9 screen share at **`x=0, y=90, w=960, h=540`** (`CROP = "crop=960:540:0:90"`).
- `assemble.py` scales that exact 16:9 slice `2×` via Lanczos to `1920×1080` — **100% lecture content, 0% Meet avatars/black bars**.
- If the recording is already full-screen 16:9, set `CROP = None` in `plan.py`.

### 3. Detect Silences & Transcribe
- Find dead-air pauses > 7.5s:
  ```bash
  ffmpeg -i session_raw.mp4 -af silencedetect=noise=-35dB:d=7.5 -f null - 2> silences.txt
  ```
- For chapter boundaries and repeated/broken segments, extract a 16 kHz mono MP3 and run [`scripts/transcribe_colab.py`](./scripts/transcribe_colab.py) on a Colab GPU (`openai/whisper-large-v3`).
- Cut: pre-session waiting (`TRIM_START`), post-session contest/admin chatter (`END`), silences > 7.5s, mic checks, and screen-share hiccups. Confirm `cut-list.md` with the user before full render.

### 4. Fill `plan.py`
Update every session field (see [references/example-plan.py](./references/example-plan.py)):
- `SRC`, `OUTPUT_NAME`, `CROP`
- `SESSION_EYEBROW` (e.g. `"ICPC HUE 2027 · Session #06"`)
- `SESSION_TITLE_LINES` (e.g. `["STL & Data Structures", "in C++"]`) — **verify this matches the actual session topic!**
- `TRIM_START`, `END`, `CUTS`, and `PARTS` (`en`, pure Arabic `ar`, one-line `sub`, original `start` second).
- Run `python3 plan.py` to inspect final duration and YouTube timestamps.

### 5. Render HyperFrames Overlays (~1 min)
```bash
python3 gen_overlays.py
npx -y hyperframes render cards -o out/cards.mp4 --fps 30
npx -y hyperframes render lowers --format webm -o out/lowers.webm --fps 30
```
- Verify `cards.mp4` at `t=4s` (`ffmpeg -ss 4 -i out/cards.mp4 -vframes 1 /tmp/agenda.png`) to confirm the **correct session title** and single-line alignment of all chapters before encoding video chunks!
- Arabic titles MUST use pure Arabic wording (mixing Latin tokens mid-phrase breaks RTL glyph order) and render in the bundled `NotoKufiArabic-Bold.ttf`.

### 6. Master the Full Audio Track (~6–10 min)
```bash
./audio.sh session_raw.mp4 audio
```
Runs the proven broadcast speech DSP chain:
`highpass=80Hz` → `lowpass=7800Hz` → `afftdn` spectral denoise → `-2.5 dB @ 220Hz` mud cut → `+2.5 dB @ 3.2kHz` presence boost → `deesser` → `dynaudnorm` → `acompressor` → **2-pass linear EBU R128 `loudnorm` (`-16 LUFS`, `-1.5 dBTP` true peak)**.

> **Warning on Audacity Direct MP4 Import:** Do not import 2+ hour Google Meet VFR MP4s directly into Audacity (`Import2` can silently truncate around 37 min). Always process via `audio.sh` (or extract a full WAV via `ffmpeg` first if running optional Audacity filters).

### 7. Review Part 1, Then Full Parallel Render
```bash
python3 assemble.py --only-part 1
# Inspect review_part1.mp4 card, fade-in, lower third, and crop!
rm -rf out/work
python3 assemble.py
```
`assemble.py` encodes each chunk in parallel (`max_workers=2`) into `out/work/`, stitches `audio_final.wav` with soft blue-transition whooshes, losslessly concatenates (`-c:v copy -movflags +faststart`), and writes YouTube-ready `out/chapters.txt` (`MM:SS` under 1 hour, `H:MM:SS` at 1 hour+, see [references/example-chapters.txt](./references/example-chapters.txt)).

### 8. Run Mandatory QA Audit (`verify_all.py`)
```bash
python3 verify_all.py
```
Must confirm ALL five gates before handing off:
1. **Streams & Sync:** `1920×1080`, `30 fps`, `48000 Hz`, **`A/V DRIFT: 0.000s`** (`< 0.05s`).
2. **Audio Loudness:** Consistent `-17` to `-20 dB` mean volume and `-1.5 dB` peak across all 5 slices (`start`, `25%`, `50%`, `75%`, `end`).
3. **Decode Integrity:** `DECODE AUDIT: PASS (0 errors)`.
4. **Visual Sheets:** Visually open `verification/00_agenda.png`, `verification/all_cards.png`, `verification/all_lowers.png`, and `verification/end_minus_5s.png`.
5. **Privacy Check:** Confirm zero Google Meet participant tiles, student names, or stray desktop windows appear in the cropped output.

## Common Gotchas
- **`out/work/` cache:** `assemble.py` skips any segment file that already exists in `out/work/`. If you only fix the opening card, delete `out/work/000_agenda.mp4` and re-run to remux in ~30s! If you change cuts or timings, `rm -rf out/work`.
- **Never single-pass filter_complex a 2-hour video:** `ffmpeg` dies silently around ~17 minutes of output on huge trim/concat video filtergraphs. Always use `assemble.py`'s chunked pipeline.
- **Background jobs:** On long renders (15–30 min), run inside a tracked background process / `tmux`, never fragile detached shells.
