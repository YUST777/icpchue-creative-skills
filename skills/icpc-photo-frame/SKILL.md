---
name: icpc-photo-frame
description: >-
  Apply the official ICPC HUE Season 2026/2027 Royal Blue gradient photo frame,
  institutional logos (Faculty of AI, Horus University HUE, ICPC HUE), and
  optional Signal Yellow award/event badges to single event photos or entire
  photo albums. Use when the user asks to frame photos, add the blue ICPC HUE
  frame, watermark event pictures, or batch-brand orientation/contest photos.
---

# ICPC HUE Blue Event Photo Framer

Apply the exact Season 2026/2027 ICPC HUE blue vignette, corner institutional lockups, and optional bottom-right yellow award badge to any photo (Landscape, Portrait, or Square) with zero manual Photoshop work.

> **Visual Target:** Inspect [references/visual-examples.png](./references/visual-examples.png) to see before/after outputs for Landscape + Award Badge, Clean Landscape, and Portrait auto-scaling.

## Workflow Graph

```mermaid
flowchart LR
    A[Raw Photo / Folder<br/>+ Optional CSV Badges] --> B[EXIF Auto-Orient<br/>+ Optional Max-Dim Resize]
    B --> C[Royal Blue Scrims #0A3396<br/>Top 22.5% · Bottom 34.0%]
    C --> D[Adaptive Scale Unit<br/>u = min 0.065H, 0.058W]
    D --> E[Place Top Logos<br/>TL: AI Faculty · TR: HUE White]
    E --> F[Bottom-Left Lockup<br/>ICPC HUE Badge · Rule · Wordmark]
    F --> G{Badge Provided?}
    G -->|Yes| H[Bottom-Right Badge<br/>Yellow Title · Rule · Subtitle]
    G -->|No| I[Export HQ JPG / WebP]
    H --> I
    I --> J[Visual Spot-Check<br/>Landscape + Portrait]
```

## Setup (Once per Machine)

```bash
pip install -r skills/icpc-photo-frame/scripts/requirements.txt
```

Requires Python 3.10+, `Pillow`, and `numpy`. All brand PNGs and static `Montserrat` fonts are bundled inside [`assets/`](./assets/).

## Commands

### 1. Single Event Photo (Clean — No Bottom-Right Badge)
```bash
python3 skills/icpc-photo-frame/scripts/frame_photo.py \
  raw/photo.jpg framed/photo.jpg
```

### 2. Single Photo With Award / Category Badge
```bash
python3 skills/icpc-photo-frame/scripts/frame_photo.py \
  raw/team_2ma.jpg framed/team_2ma.jpg \
  --badge-title "1ST PLACE" \
  --badge-sub "Team 2MA"
```

Common badge pairs:
- Winners: `--badge-title "1ST PLACE" --badge-sub "Team 2MA"` (2ND, 3RD, 4TH, 5TH)
- Certificates: `--badge-title "CERTIFICATES" --badge-sub "ECPC 2026 Qualifications"`
- Speakers / Guests: `--badge-title "ORIENTATION DAY" --badge-sub "Season 2026/2027"`
- Contests: `--badge-title "LOCAL CONTEST" --badge-sub "Level 0 · Round 1"`

### 3. Batch-Frame an Entire Folder (Consistent Social Web Size)
```bash
python3 skills/icpc-photo-frame/scripts/frame_photo.py \
  raw_album/ framed_album/ --max-dim 1400
```

### 4. Batch-Frame With Per-Photo Custom Badges via CSV
Create a CSV matching [references/batch-example.csv](./references/batch-example.csv):
```csv
filename,badge_title,badge_sub
IMG_001.jpg,1ST PLACE,Team 2MA
IMG_002.jpg,2ND PLACE,Team El5odr
IMG_003.jpg,CERTIFICATES,ECPC 2026 Qualifications
IMG_004.jpg,,
```
Then run:
```bash
python3 skills/icpc-photo-frame/scripts/frame_photo.py \
  raw_album/ framed_album/ --csv badges.csv --max-dim 1400
```
Rows with empty `badge_title`/`badge_sub` (or photos not listed in the CSV) receive the clean event frame without a bottom-right badge.

## Optional Flags

| Flag | Default | Purpose |
|---|---|---|
| `--badge-title` | `""` | Uppercase Signal Yellow `#F8C828` label bottom-right |
| `--badge-sub` | `""` | Crisp white subtitle under the white rule |
| `--csv` | `None` | Per-file badge mapping in batch mode |
| `--max-dim` | `0` (original) | Downscale longest edge (use `1400` for Facebook/Instagram web sets, `0` for print/archive) |
| `--quality` | `94` | JPEG/WebP quality (`subsampling=0` for sharp red/yellow text) |
| `--no-ai-logo` | off | Hide top-left Faculty of AI logo (e.g., off-campus external events) |
| `--no-hue-logo` | off | Hide top-right HUE logo |

## QA Checklist (Mandatory Before Delivering an Album)

1. Open at least **1 landscape**, **1 portrait**, and **1 badged** output image.
2. Confirm no EXIF rotation bug (vertical phone shots stay upright).
3. Confirm no person's face is covered by the top logos or bottom lockup (crop/pad the source photo first if a face sits in the very top-left or bottom corners).
4. Confirm bottom-right badge text is concise (<= 22 characters) so it never collides with the bottom-left `ICPC HUE` lockup on narrow portrait frames.

See [references/frame-spec.md](./references/frame-spec.md) for the complete pixel-level mathematical specification.
