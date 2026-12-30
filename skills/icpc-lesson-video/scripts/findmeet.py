"""Find full or half-screen Google Meet windows (names, faces) by the red hang-up pill on Meet's bottom bar.

Prints a BLUR list for plan.py (original seconds) and writes meet_sheet.png, one frame per hit.
shortcut: tuned to a 1280x720 recording of a maximised or half-screen Meet window, sampled at 1 fps;
retune the pill position for other layouts. The small floating popup is deliberately ignored.
"""
import io
import subprocess

import numpy as np
from PIL import Image, ImageDraw

import plan

W, H = 480, 270
crop = f"{plan.CROP}," if plan.CROP else ""


def has_meet(f):
    for row in (f[232:255, :, 0] > 170) & (f[232:255, :, 1] < 90) & (f[232:255, :, 2] < 90):
        run = 0
        for x, red in enumerate(row):
            run = run + 1 if red else 0
            mid = x - run // 2
            # pill at the full-window or right-half position, on Meet's dark bar
            if run >= 7 and (150 <= mid <= 190 or 270 <= mid <= 305) \
                    and (f[243, max(0, x - 40):x + 40].sum(1) < 110).mean() > 0.45:
                return True
    return False


proc = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", plan.SRC, "-vf",
                         f"fps=1,{crop}scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                        stdout=subprocess.PIPE)
hits, t = [], 0
while len(buf := proc.stdout.read(W * H * 3)) == W * H * 3:
    if has_meet(np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(int)):
        if hits and t - hits[-1][1] <= 3:
            hits[-1][1] = t
        else:
            hits.append([t, t])
    t += 1
if proc.wait() or not t:
    raise SystemExit("ffmpeg failed; no scan result")

print("BLUR = [")
for a, b in hits:
    print(f"    ({max(0, a - 2)}, {b + 2}),")
print("]")
print(f"{len(hits)} hits in {t} s scanned")

if hits:
    sheet = Image.new("RGB", (5 * W, (len(hits) + 4) // 5 * H))
    for k, (a, b) in enumerate(hits):
        png = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", str((a + b) / 2), "-i", plan.SRC,
                                       "-frames:v", "1", "-vf", f"{crop}scale={W}:{H}", "-f", "image2pipe", "-c:v", "png", "-"])
        im = Image.open(io.BytesIO(png)).convert("RGB")
        draw = ImageDraw.Draw(im)
        draw.rectangle([0, 0, 90, 16], fill="black")
        draw.text((3, 3), f"{a}-{b}", fill="yellow")
        sheet.paste(im, (k % 5 * W, k // 5 * H))
    sheet.save("meet_sheet.png")
