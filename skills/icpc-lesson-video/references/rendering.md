# Lesson video rendering kit

Use the parts that match the job. A chapter-text correction may only need the existing timeline and master. A new full edit needs a source-based timeline, graphics and audio prepared for assembly.

## Workspace and timeline

The kit uses FFmpeg/ffprobe with libx264, libvpx-vp9 and AAC, Python 3.10+ with Pillow for contact sheets, and Node.js 22+ with the bundled HyperFrames version for graphics.

For a new edit, set `SKILL` to the directory containing this skill and `EDIT` to a new work directory. Use an absolute recording path when making the link.

```bash
mkdir -p "$EDIT"/{out,audio,cards,lowers}
ln -s "/absolute/path/to/recording.mp4" "$EDIT/session_raw.mp4"
cp "$SKILL"/scripts/{plan.py,assemble.py,gen_overlays.py,verify_all.py,audio.sh,findmeet.py} "$EDIT/"
for project in cards lowers; do
  cp -r "$SKILL/assets" "$SKILL"/scripts/{package.json,hyperframes.json,meta.json} "$EDIT/$project/"
done
cd "$EDIT"
```

Replace the example values in [plan.py](../scripts/plan.py) with the actual recording, title, crop, trim times, cuts, and chapters. `TRIM_START`, `END`, `CUTS`, and each part's `start` are in source seconds. The first part should start at the first kept teaching segment. Use strictly increasing chapter starts within the trim and ensure each chapter has some retained footage. Inspect `~/.icpc-venv/bin/python plan.py` for duration and approximate chapter positions. The final chapter file comes from the frame counts in assembly.

For a 1280×720 Meet recording whose screen share actually occupies `x=0, y=90, w=960, h=540`, use `CROP = "crop=960:540:0:90"`. Confirm that rectangle in sampled frames. Use `CROP = None` for a clean 16:9 source. The assembler scales its input area to 1920×1080. For another aspect ratio or a changing layout, adapt the per-section framing or pad to 16:9 before assembly to preserve proportions and maintain sync.

`silencedetect` can suggest cut candidates. Review them against the lesson. The transcript comes from Whisper large-v3 on Colab ([transcribe_colab.py](../scripts/transcribe_colab.py), SKILL.md Step 4b A) or, without Colab, faster-whisper medium locally (4b B).

```bash
ffmpeg -ss 300 -i session_raw.mp4 -frames:v 1 frame.png
ffmpeg -i session_raw.mp4 -af silencedetect=noise=-35dB:d=7.5 -f null - 2> silences.txt
```

## Graphics, audio, and assembly

The audio and graphics can be prepared independently once the source and chapter plan are set. Use [example-plan.py](./example-plan.py) as a worked example. See the [design system](./design-system.md) for graphics and typography.

```bash
~/.icpc-venv/bin/python gen_overlays.py
npm --prefix cards run render -- --output ../out/cards.mp4 --fps 30
npm --prefix lowers run render -- --format webm --output ../out/lowers.webm --fps 30
bash audio.sh session_raw.mp4 audio
```

The graphics are short. Keep the lower-third WebM transparent. If you move a title or adjust the English and Arabic copy, check both the graphic and its position over a real part. The audio helper writes `audio/clean.wav` from the full source so assembly can apply the same cut times to picture and speech.

```bash
~/.icpc-venv/bin/python assemble.py --only-part 1   # optional quick preview, choose a representative chapter
~/.icpc-venv/bin/python assemble.py                 # out/<OUTPUT_NAME> and out/chapters.txt
~/.icpc-venv/bin/python verify_all.py
```

Assembly reuses encoded pieces in `out/work/`. Reuse them for an unchanged retry. After a crop, timing, or graphics change, move the cache aside or rebuild the affected pieces so stale chunks do not enter the master.

## Reviewing the master

Compare duration, audio/video drift, and the chapter list against the intended cut. The kit is designed for 1920×1080 at 30 fps with 48 kHz audio. The audit reports drift and slice volume diagnostics and produces agenda, card, lower-third, and ending stills in `verification/`. Read its results and listen across representative cuts. A good decode scan and sample volume alone cannot show whether speech was clipped, a lower third obscures code, or names are visible during a layout change.
