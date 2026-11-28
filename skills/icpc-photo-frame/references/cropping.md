# Crop photos around the subject

Choose the crop from the brief and the actual photo. A consistent album can share a canvas ratio while each shot keeps its own composition.

| Photo | What to keep in the composition |
|---|---|
| Orientation or group photo | Everyone in the group, including people at the edges. Keep event signage if it identifies the occasion. |
| Award or certificate handover | Presenter and recipient, their hands, and the award or certificate. Check that the frame and badge leave it readable. |
| Speaker or workshop | The speaker and any screen, whiteboard or gesture needed to understand what is happening. |
| Contest or event coverage | The people doing the activity and enough of the room, desks or banner to show the event. |
| Portrait or detail | The intended subject with comfortable space around it. Put the emphasis where the photo has room. |

## How to set the crop

Read the oriented image before measuring. Pick the delivery ratio from the request or destination. If the destination is open, retain the useful composition of each photo. Choose a tighter crop only when it improves the shot.

For a fixed ratio, record a box that covers the full subject and enough surrounding space for the composition. Use `LEFT,TOP,RIGHT,BOTTOM` pixel coordinates on the full-resolution image **after EXIF rotation** and before resizing. The helper places the largest crop of the target ratio around that box. If it cannot contain the box, or no box is supplied, the helper keeps the whole image and fills the gap with a blurred copy of the photo.

```bash
python3 scripts/frame_photo.py award.jpg framed.jpg \
  --aspect 4:5 --keep-box 930,240,2180,1670
```

For an album, add the optional `aspect` and `keep_box` columns to the badge CSV. A row's aspect can override the command-line default. Empty box entries preserve the whole composition, with blurred fill if an aspect ratio needs it.

```csv
filename,badge_title,badge_sub,aspect,keep_box
speaker.jpg,,,4:5,"1200,182,2220,1760"
group.jpg,,,16:9,"112,210,3380,1890"
award.jpg,1ST PLACE,Team 2MA,4:5,"930,240,2180,1670"
```

```bash
python3 scripts/frame_photo.py raw_album/ framed_album/ --csv framing.csv --max-dim 1400
```

The box controls cropping. Check the branded result too, since the scrims and corner artwork can still affect what is visible. Review each changed crop for cut-off people, event context, readability and brand clearance. If a frame overlaps someone, widen or reframe the crop, or pad the source on a copy to make room for the artwork. When a short badge still competes with the subject, use the clean frame.
