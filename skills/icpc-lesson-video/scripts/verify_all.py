"""End-to-end QA audit for a rendered ICPC HUE lesson video.

Checks:
  1. Video/audio specs and A/V duration drift (must be < 0.05s)
  2. Audio loudness consistency across 5 timeline slices (start, 25%, 50%, 75%, end)
  3. Full decode integrity scan (`ffmpeg -v error -f null -` must print nothing)
  4. Contact sheets of: opening agenda card, ALL part title cards, ALL lower thirds, and ending frame

Usage:
    python3 verify_all.py             # runs full QA audit into verification/
    python3 verify_all.py --fast      # skip full null decode scan
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import assemble
import plan

HERE = Path(__file__).parent
FINAL = HERE / "out" / getattr(plan, "OUTPUT_NAME", "session_final.mp4")
VER = HERE / "verification"
VER.mkdir(exist_ok=True)


def main():
    fast = "--fast" in sys.argv
    if not FINAL.exists():
        raise SystemExit(f"Missing final video: {FINAL}")

    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(FINAL)
    ]))
    v = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in probe["streams"] if s["codec_type"] == "audio"][0]
    v_dur, a_dur = float(v["duration"]), float(a["duration"])
    drift = abs(v_dur - a_dur)

    print(f"VIDEO: {v['width']}x{v['height']} {v['r_frame_rate']}fps {v['pix_fmt']} dur={v_dur:.3f}s")
    print(f"AUDIO: {a['codec_name']} {a['sample_rate']}Hz ch={a['channels']} dur={a_dur:.3f}s")
    print(f"A/V DRIFT: {drift:.3f}s ({'PASS' if drift < 0.05 else 'FAIL'})")

    # Audio loudness across 5 slices
    slices = [
        ("start_2m", min(120, int(v_dur * 0.1))),
        ("25pct", int(v_dur * 0.25)),
        ("50pct", int(v_dur * 0.50)),
        ("75pct", int(v_dur * 0.75)),
        ("end_1m", max(0, int(v_dur - 60))),
    ]
    for label, ss in slices:
        res = subprocess.run([
            "ffmpeg", "-nostdin", "-ss", str(ss), "-t", "30", "-i", str(FINAL),
            "-af", "volumedetect", "-f", "null", "-"
        ], capture_output=True, text=True)
        mean = [l for l in res.stderr.splitlines() if "mean_volume" in l]
        mx = [l for l in res.stderr.splitlines() if "max_volume" in l]
        m_str = mean[0].split(":", 1)[1].strip() if mean else "?"
        x_str = mx[0].split(":", 1)[1].strip() if mx else "?"
        print(f"AUDIO {label:>8} (@{ss:4d}s): mean={m_str} | max={x_str}")

    # Extract agenda, every part card, every lower third, and end-5s
    segs = assemble.build_segments(None)
    chaps = assemble.chapters(segs)
    card_imgs, lt_imgs = [], []
    print("\nCHAPTERS:")
    for idx, (t, name) in enumerate(chaps):
        print(f"  {idx:02d} @ {t:7.2f}s ({plan.format_time(t):>7}) : {name}")
        if idx == 0:
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{t + 4.0:.2f}",
                            "-i", str(FINAL), "-vframes", "1", str(VER / "00_agenda.png")], check=True)
        else:
            cp = VER / f"card_{idx:02d}.png"
            lp = VER / f"lower_{idx:02d}.png"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{t + 1.8:.2f}",
                            "-i", str(FINAL), "-vframes", "1", str(cp)], check=True)
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{t + plan.CARD_SECONDS + 2.0:.2f}",
                            "-i", str(FINAL), "-vframes", "1", str(lp)], check=True)
            card_imgs.append(cp)
            lt_imgs.append(lp)

    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{max(0.0, v_dur - 5.0):.2f}",
                    "-i", str(FINAL), "-vframes", "1", str(VER / "end_minus_5s.png")], check=True)

    # Build grid contact sheets with PIL (works for any number of parts N)
    from PIL import Image
    for name, imgs in [("all_cards.png", card_imgs), ("all_lowers.png", lt_imgs)]:
        if not imgs:
            continue
        cols = min(5, len(imgs))
        rows = math.ceil(len(imgs) / cols)
        tw, th = 480, 270
        sheet = Image.new("RGB", (cols * tw, rows * th), (6, 21, 43))
        for k, p in enumerate(imgs):
            r, c = divmod(k, cols)
            sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS), (c * tw, r * th))
        sheet.save(VER / name, optimize=True)
        print(f"Saved {VER / name}")

    if not fast:
        print("\nRunning full stream decode scan...")
        chk = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(FINAL), "-f", "null", "-"],
                             capture_output=True, text=True)
        if chk.stderr.strip():
            print("DECODE ERRORS FOUND:\n", chk.stderr)
            raise SystemExit(1)
        print("DECODE AUDIT: PASS (0 errors)")


if __name__ == "__main__":
    main()
