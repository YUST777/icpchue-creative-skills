---
name: icpc-photo-frame
description: Apply the official ICPC HUE blue gradient, institutional logos, and optional confirmed event or award badges to individual event photos or complete albums.
---

# ICPC HUE Blue Photo Frames

Apply the Season 2026/2027 frame to copies of the supplied photos. Preserve the event and the people in the shot. Use the [before and after examples](./references/visual-examples.png) for the visual target and the [frame specification](./references/frame-spec.md) if you need to adapt the layout or implement it in another tool.

## Decide what each photo needs

- **Regular event coverage.** Use the clean frame with the Faculty of AI emblem at top left, HUE mark at top right, and ICPC HUE lockup at bottom left. Keep the Royal Deep Blue `#0A3396` scrims at the top and bottom.
- **Confirmed winners or labeled photos.** Add the optional yellow title and white subtitle at bottom right only where the brief or verified records identify the photo. Match badge CSV rows to the exact filenames. Leave unclear shots clean and flag unmatched entries.
- **Tight crops or portraits.** Preview the shots with the least space around faces. Preserve the aspect ratio by default. Where a lockup covers a face, try a roomier crop or padding on a copy when appropriate. If badge text competes with the lockup, shorten the text with the same meaning or omit the optional badge.
- **Mixed albums.** Work from the supplied event grouping. Keep the source originals in place. Use a new output directory and check for shared filename stems, since the batch script exports each image as a JPG named after its stem. Choose the delivery size for the intended use. Keeping the original dimensions suits print or archival copies, while 1400 px on the longest edge is a useful social size.

## Available tool

[`scripts/frame_photo.py`](./scripts/frame_photo.py) uses Python 3, Pillow, and NumPy. Install from [requirements.txt](./scripts/requirements.txt) if needed. The logo PNGs and fonts are bundled. The script handles EXIF rotation and adapts the frame to the photo's orientation.

Run from the skill directory, or use the script's absolute path.

```bash
python3 scripts/frame_photo.py raw.jpg framed.jpg
python3 scripts/frame_photo.py raw.jpg framed.jpg --badge-title "1ST PLACE" --badge-sub "Team name"
python3 scripts/frame_photo.py raw_album/ framed_album/ --csv badges.csv --max-dim 1400
```

The CSV columns are `filename`, `badge_title`, and `badge_sub`. See [batch-example.csv](./references/batch-example.csv). The batch command reads one folder level. For an album organized into subfolders, process each intended folder into its corresponding output folder.

## Delivery

Return the framed image or album. Compare the output count with the requested inputs and account for skipped or unsupported files. Inspect the output at delivery size, including the orientations and badge variants present in the job. Confirm the logos and labels are legible and faces are clear. Mention any photos that need a source crop or confirmed label.
