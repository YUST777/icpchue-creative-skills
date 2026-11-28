---
name: icpc-photo-frame
description: Put the official ICPC HUE Season 2026/2027 blue frame (gradient, Faculty of AI, HUE and ICPC HUE logos, optional yellow award badge) on one event photo or a whole album. Use for any ICPC HUE event photo, winners photo, or social media album.
---

# ICPC HUE Blue Photo Frame

Follow these steps in order.

## Before you start

- `SKILL` = the absolute path of the folder that holds this `SKILL.md`. Start every shell command with `SKILL=/that/absolute/path` (set it again in each new shell).
- Windows: every command runs inside WSL (Ubuntu), set up once by `icpc-setup`. Agent shell already in Ubuntu (`uname -r` contains `microsoft`) → run commands as written. Agent shell is PowerShell, cmd or Git Bash → write each command block to a file and run it with `wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh"` (Git Bash: prefix `MSYS_NO_PATHCONV=1`). Paths must be the Ubuntu form: `C:\Users\me\a.mp4` = `/mnt/c/Users/me/a.mp4`. Details: [WINDOWS.md](../../docs/WINDOWS.md). macOS and Linux: a normal terminal.
- Run commands with `bash` (not `sh`).
- Python: always run `~/.icpc-venv/bin/python` (made in Step 1). Never `pip install` into the system Python.

## Golden rules

1. **Never touch the originals.** Always write to a new output folder.
2. **Badges only from confirmed labels.** A badge (`1ST PLACE`, team name ...) goes on a photo only when the user's brief or CSV names that exact file. Never guess who won from the picture.
3. **Never crop or retouch people** unless the user asks.
4. **Never frame a photo twice.** Before Step 3, open every input. A photo that already has any of these is *not* framed: a colored bar along the top or bottom edge, ICPC HUE / HUE / Faculty of AI logos, social media icons, a website or handle (`icpchue.com`, `@icpchue`), a sponsor strip. Move it out of the run (copy the clean ones to `<input>_raw_ok/` and run on that folder) and list it in the handoff as "already framed, send the original". Then frame the clean ones right away; do not stop to ask first.
5. **Mirrored photos** (signs or text read backwards, typical of front-camera selfies): frame them, and list them in the handoff as "mirrored, flip the original?". Never flip without the user's yes.

## Step 1. Setup (once per machine)

```bash
python3 -m venv ~/.icpc-venv            # skip if ~/.icpc-venv already exists
~/.icpc-venv/bin/pip install -q -r "$SKILL/scripts/requirements.txt"
```

Fonts and logos are bundled. Nothing else is needed.

## Step 2. Collect inputs

| Input | Default if not given |
|---|---|
| Photo file or folder | required: ask |
| Output folder | `<input folder>_framed/` |
| Use | Facebook, Instagram, WhatsApp, any social media, or not said → `--max-dim 1400`; print or archive → no `--max-dim`. Instagram also turns on the 4:5 crop below |
| Badges | none (clean frame) |

Badges given as a list in chat? Write them to `badges.csv` next to the input folder (not inside it):

```csv
filename,badge_title,badge_sub
IMG_001.jpg,1ST PLACE,Team 2MA
IMG_004.jpg,CERTIFICATES,ECPC 2026 Qualifications
```

Badge text: `badge_title` exactly as the user wrote it (the script makes it capitals). `badge_sub`: the user's words with the first letter of each word capitalised (`team el5odr` → `Team El5odr`). The user names a photo loosely (`dcc winners`)? Use the one file whose name matches those words; if two or more match, ask.

`filename` is the exact file name (or the name without extension). Leave both badge cells empty for a clean frame. Example: [batch-example.csv](./references/batch-example.csv).

## Step 3. Run

Pick the one command that matches:

```bash
# one photo, clean
~/.icpc-venv/bin/python "$SKILL/scripts/frame_photo.py" raw.jpg framed.jpg --max-dim 1400

# one photo, with badge
~/.icpc-venv/bin/python "$SKILL/scripts/frame_photo.py" raw.jpg framed.jpg --badge-title "1ST PLACE" --badge-sub "Team 2MA" --max-dim 1400

# whole folder (one level, not subfolders), badges from CSV
~/.icpc-venv/bin/python "$SKILL/scripts/frame_photo.py" raw_photos/ framed_photos/ --csv badges.csv --max-dim 1400
```

**Crop to 4:5 only when the user says the photos are for Instagram.** Any other use (Facebook, WhatsApp, print, not said) → no crop, every photo keeps its own shape. For Instagram: tall photos are cropped to `4:5` around the people; wide photos (e.g. 1920×1080) stay as they are (the script keeps them automatically). Never pad, never add bars.

1. Get each photo's size after rotation: `~/.icpc-venv/bin/python -c "from PIL import Image, ImageOps; import sys; [print(f, ImageOps.exif_transpose(Image.open(f)).size) for f in sys.argv[1:]]" raw_photos/*`
2. Open the photo. Find the **smallest** box that holds every person who is part of the moment (speaker, award group, team), plus any certificate, screen or sign that tells the story. Never box the whole photo: background audience, ceiling, floor and empty walls stay outside the box. A crowd photo (the audience is the subject): box the rows of faces only, not the ceiling or floor ([cropping.md](./references/cropping.md) has what to keep per photo type). Write it as `LEFT,TOP,RIGHT,BOTTOM` pixels: estimate each edge as a fraction of width/height, multiply by the size from step 1.
3. One photo: add `--aspect 4:5 --keep-box L,T,R,B`. Album: add `aspect` and `keep_box` columns to the CSV (empty `keep_box` = photo stays in its original shape).
4. Check every output at full size: nobody in the box cut at an edge. Someone cut → make the box bigger and rerun. Script prints `kept original shape` → the people do not fit the ratio; that photo stays as it was. This is correct. Never pad or add bars.

Album with subfolders: run the folder command once per subfolder, into a matching output subfolder.

Script output to act on:
- `WARNING: CSV rows with no matching photo: ...` → list these names to the user in the handoff.
- `Two inputs share a name ...` (e.g. `IMG_1.jpg` and `IMG_1.png`) → copy the folder to `<input>_unique/`, in the copy rename the second file to `<name>_2.<ext>` (`IMG_1_2.png`), run on the copy. Tell the user the renamed names.
- `No images found` → wrong folder; check the path.

Output is always `.jpg`, named after the input. Supported inputs: jpg, jpeg, png, webp, bmp, tif, tiff. HEIC is not supported: convert first (`heif-convert` on Linux, `sips -s format jpeg` on macOS).

## Step 4. Check

1. Count: `ls <output folder> | wc -l` must equal the number of supported input files. Name any skipped file.
2. Album of 30 photos or fewer: open every output. Larger: open one landscape, one portrait, one square (if present) and every badged photo. Confirm:
   - [ ] All three logos visible and sharp, not on a face.
   - [ ] Badge text fully inside the photo, not touching the ICPC HUE lockup on the left.
   - [ ] Faces are not hidden by the bottom gradient.
   - [ ] No old bar, logo, icon or sponsor strip under the new logos. If you see one, golden rule 4 was missed: delete that output and list the photo.
3. Problem found:
   - Logo covers a face → keep the framed photo as is and list it in the handoff as "logo covers a face, needs a looser source photo".
   - Badge text too long (hits the left lockup) → drop the last word of `badge_sub` (e.g. `Team El5odr Squad` → `Team El5odr`) and rerun that one photo; repeat until it fits. Never change `badge_title`.

## Step 5. Hand over

Send the output folder (or the single photo). Message, three short lines:
1. `N photos framed, M with badges.`
2. Unmatched CSV rows or skipped files, or "none".
3. Photos skipped as already framed, mirrored photos, and photos that need a different source crop, or "none".

Frame math and colors, for rebuilding it in another tool: [frame-spec.md](./references/frame-spec.md). Look target: [visual-examples.png](./references/visual-examples.png).
