---
name: icpc-photo-frame
description: Put the official ICPC HUE Season 2026/2027 blue frame (gradient, Faculty of AI, HUE and ICPC HUE logos, optional yellow award badge) on one event photo or a whole album. Use for any ICPC HUE event photo, winners photo, or social media album.
---

# ICPC HUE Blue Photo Frame

Follow these steps in order. `SKILL` means the folder that contains this `SKILL.md`. Use its absolute path in commands.

## Golden rules

1. **Never touch the originals.** Always write to a new output folder.
2. **Badges only from confirmed labels.** A badge (`1ST PLACE`, team name ...) goes on a photo only when the user's brief or CSV names that exact file. Never guess who won from the picture.
3. **Never crop or retouch people** unless the user asks.

## Step 1. Setup (once per machine)

```bash
python3 -m pip install -r "$SKILL/scripts/requirements.txt"
```

Fonts and logos are bundled. Nothing else is needed.

## Step 2. Collect inputs

| Input | Default if not given |
|---|---|
| Photo file or folder | required: ask |
| Output folder | `<input folder>_framed/` |
| Use | social media → `--max-dim 1400`; print/archive → no `--max-dim` |
| Badges | none (clean frame) |

Badges given as a list in chat? Write them to `badges.csv` yourself:

```csv
filename,badge_title,badge_sub
IMG_001.jpg,1ST PLACE,Team 2MA
IMG_004.jpg,CERTIFICATES,ECPC 2026 Qualifications
```

`filename` is the exact file name (or the name without extension). Leave both badge cells empty for a clean frame. Example: [batch-example.csv](./references/batch-example.csv).

## Step 3. Run

Pick the one command that matches:

```bash
# one photo, clean
python3 "$SKILL/scripts/frame_photo.py" raw.jpg framed.jpg --max-dim 1400

# one photo, with badge
python3 "$SKILL/scripts/frame_photo.py" raw.jpg framed.jpg --badge-title "1ST PLACE" --badge-sub "Team 2MA" --max-dim 1400

# whole folder (one level, not subfolders), badges from CSV
python3 "$SKILL/scripts/frame_photo.py" raw_photos/ framed_photos/ --csv badges.csv --max-dim 1400
```

Album with subfolders: run the folder command once per subfolder, into a matching output subfolder.

Script output to act on:
- `WARNING: CSV rows with no matching photo: ...` → list these names to the user in the handoff.
- `Two inputs share a name ...` → stop. Copy the inputs to a temp folder with unique names, run again on that copy.
- `No images found` → wrong folder; check the path.

Output is always `.jpg`, named after the input. Supported inputs: jpg, jpeg, png, webp, bmp, tif, tiff. HEIC is not supported: convert first (`heif-convert` on Linux, `sips -s format jpeg` on macOS).

## Step 4. Check

1. Count: number of output files = number of supported input files. Name any skipped file.
2. Open at least one landscape, one portrait and every badged photo. Confirm:
   - [ ] All three logos visible and sharp, not on a face.
   - [ ] Badge text fully inside the photo, not touching the ICPC HUE lockup on the left.
   - [ ] Faces are not hidden by the bottom gradient.
3. Problem found:
   - Logo covers a face → leave the photo clean and list it as "needs a looser source crop".
   - Badge text too long (hits the left lockup) → shorten it with the same meaning (e.g. `Team El5odr Squad` → `Team El5odr`), rerun that one photo.

## Step 5. Hand over

Send the output folder (or the single photo). Message, three short lines:
1. `N photos framed, M with badges.`
2. Unmatched CSV rows or skipped files, or "none".
3. Photos that need a different source crop, or "none".

Frame math and colors, for rebuilding it in another tool: [frame-spec.md](./references/frame-spec.md). Look target: [visual-examples.png](./references/visual-examples.png).
