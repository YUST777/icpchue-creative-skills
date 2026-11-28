---
name: icpc-event-reel
description: Make a vertical 9:16 ICPC HUE event reel (Facebook/Instagram/TikTok) from event photos, in the style of the Orientation Day reel - title card, blue-framed photos with yellow section labels, "TOP 5" style stat cards, logo outro with follow-us icons, and music. Use for any ICPC HUE event recap reel or short.
---

# ICPC HUE Event Reel

Follow these steps in order. Do not invent names, titles, numbers or dates.

## Before you start

- `SKILL` = the absolute path of the folder that holds this `SKILL.md`. Start every shell command with `SKILL=/that/absolute/path` (set it again in each new shell).
- Windows: every command runs inside WSL (Ubuntu), set up once by `icpc-setup`. Agent shell already in Ubuntu (`uname -r` contains `microsoft`) → run commands as written. Agent shell is PowerShell, cmd or Git Bash → write each command block to a file and run it with `wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh"` (Git Bash: prefix `MSYS_NO_PATHCONV=1`). Paths must be the Ubuntu form: `C:\Users\me\a.mp4` = `/mnt/c/Users/me/a.mp4`. Details: [WINDOWS.md](../../docs/WINDOWS.md). macOS and Linux: a normal terminal.
- Run commands with `bash` (not `sh`).
- Python: always run `~/.icpc-venv/bin/python` (made in Step 1). Never `pip install` into the system Python.

## Golden rules

1. **Only facts the user gave.** Event name, date, place, people's names and titles, team counts and places come from the user's message or files. Never read a name, place or date off a photo, banner, badge or cheque, and never guess a title. Missing → ask; meanwhile leave that photo's `sub` as the section's `sub`.
2. **Never touch the originals.** The script copies and resizes photos into the project.
3. **Music only from the user.** No music file given → render without music and say so. Never download music.
4. **Use raw photos** when the user has them. A photo that already has logos or a bottom bar is still used as is; list its file name in the handoff ("already framed, send the raw one").

## Step 1. Setup (once per machine)

```bash
python3 -m venv ~/.icpc-venv            # skip if ~/.icpc-venv already exists
~/.icpc-venv/bin/pip install -q pillow
ffmpeg -version | head -1               # must print a version
node --version                          # must be v22 or newer
```

Missing? Linux: `sudo apt install ffmpeg`, Node 22 via `nvm install 22`. macOS: `brew install ffmpeg node@22`. The first render downloads HyperFrames and a headless Chrome; it needs internet once.

## Step 2. Collect inputs

| Input | Default |
|---|---|
| Photos folder | required: ask |
| Event title (`Orientation Day`) | ask; not given → the event name in the user's message (`dcc` → `DCC`) |
| Place and date (`Horus University – Egypt · 17.10.2026`) | ask; not given → `"place_date": ""` (line is hidden) |
| Sections: label + which photos + subtitle | build from the user's brief; see Step 3 |
| People names/titles, team counts | only if the user gave them |
| Music file (mp3/m4a/wav) | none |
| Output folder `OUT` | `<photos folder>_reel` (absolute path). Start every shell command with `OUT=/that/absolute/path` too. |

## Step 3. Write `reel.json`

Make `reel.json` next to the photos folder. Copy the shape of [example-reel.json](./references/example-reel.json) (the real Orientation Day reel). Rules:

- `intro_photo`: the widest crowd/hall photo. It also sits behind the title card.
- `sections`: in the order things happened at the event. Each section is either
  - photos: `{ "label": "...", "sub": "...", "photos": [...] }`. `label` ≤ 24 characters (shown in yellow capitals). `sub` ≤ 40 characters; no fact for it → `"sub": ""`.
  - a stat card: `{ "stat": "TOP 5", "sub": "Teams · ECPC 2026" }`. Put it right before the section it introduces. Words with digits turn yellow.
- A photo is `"photos/x.jpg"`, or `{ "file": "photos/x.jpg", "sub": "Name · Title" }` for a photo of one named person, plus optional `"fit": true` and `"focus": 0.0–1.0` (see Step 4).
- Which photos: the ones the user pointed at (by folder or by name, e.g. "dcc" → files with `dcc` in the name). More than 35 → keep the sharpest, drop near-duplicates.
- `photo_seconds`: 1.5 for 10 or more photos, 2.0 for fewer. Length ≈ 3 s + photo_seconds × photos + 1.6 s × stat cards + 4 s. A short reel from few photos is fine; say the length in the handoff.
- Stat cards only with numbers the user gave. None given → no stat cards.
- Section labels without a brief: one section per kind of photo, plain words for what the photo shows (`Opening talk`, `Winners`, `Group photo`), no names.
- Only `jpg`, `jpeg`, `png`, `webp`. HEIC: convert first (`heif-convert` on Linux, `sips -s format jpeg` on macOS).
- Optional: `"tagline": ["line 1", "line 2"]` and `"website"`; defaults are the official ICPC HUE ones. Leave them out.

No sections given by the user? Use this default order, only for photos that fit: hall/crowd → speakers → talks → awards → certificates → group photo last with `"fit": true`.

## Step 4. Check the framing

```bash
~/.icpc-venv/bin/python "$SKILL/scripts/gen_reel.py" reel.json "$OUT"/project --check
```

Open `$OUT/project/crops.jpg`. Each tile is exactly what the reel shows. For each tile:

| You see | Fix in `reel.json` |
|---|---|
| A face cut by the left/right edge, subject on the left | `"focus": 0.2` (0 = keep left edge, 1 = keep right edge) |
| Subject on the right | `"focus": 0.8` |
| Wide group photo, people cut on both sides | `"fit": true` (whole photo on a blurred background) |
| Fine | nothing |

Rerun `--check` until every tile is fine.

## Step 5. Build and render

```bash
~/.icpc-venv/bin/python "$SKILL/scripts/gen_reel.py" reel.json "$OUT"/project
npm --prefix "$OUT"/project run render -- --output "$OUT/reel_silent.mp4" --fps 30
bash "$SKILL/scripts/finish.sh" "$OUT"/reel_silent.mp4 /path/to/music.mp3 "$OUT"/<event>-reel.mp4    # or: none
```

The first command prints the length. Render takes about 15 s of waiting per 1 s of reel. Ignore `HyperFrames skills out of date` messages. `finish.sh` must print `DONE`.

`reel.json problems: ...` → fix each listed line and rerun.

## Step 6. Check

```bash
mkdir -p "$OUT"/check && for t in 0.5 2 4 8 12 16 20; do ffmpeg -nostdin -loglevel error -y -ss $t -i "$OUT"/<event>-reel.mp4 -frames:v 1 -vf scale=540:960 "$OUT"/check/t$t.png; done
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"/<event>-reel.mp4); ffmpeg -nostdin -loglevel error -y -ss $(python3 -c "print($D-1)") -i "$OUT"/<event>-reel.mp4 -frames:v 1 -vf scale=540:960 "$OUT"/check/end.png
```

Open every image in `$OUT/check/` (times past the end make no image; that is fine). All must be true:

- [ ] `t2.png`: title card, logo, "ICPC HUE", the title in yellow, place and date.
- [ ] Photo frames: logos top-left and top-right, yellow label bottom-left, readable, not on a face.
- [ ] Compare with [visual-examples.jpg](./references/visual-examples.jpg): same layout and colors.
- [ ] `end.png`: logo, tagline, FOLLOW US icons, website.
- [ ] Size 1080×1920, length as printed in Step 5: `ffprobe -v error -show_entries stream=width,height:format=duration -of csv=p=0 "$OUT"/<event>-reel.mp4`.

## Step 7. Hand over

Send `$OUT/<event>-reel.mp4`. Then, in short lines:
1. Length and number of photos used.
2. Names, titles or numbers you still need from the user, or "none".
3. "No music" if none was given.

Look target: [visual-examples.jpg](./references/visual-examples.png) (frames from the real Orientation Day reel).
