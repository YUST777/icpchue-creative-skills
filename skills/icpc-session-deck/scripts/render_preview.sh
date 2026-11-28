#!/usr/bin/env bash
# Convert a generated .pptx into PNG slide previews and a contact sheet for visual QA.
# Requires: libreoffice (soffice), pdftoppm, python3 + Pillow.
# Usage: ./render_preview.sh path/to/deck.pptx [output_dir]
set -euo pipefail

PPTX="${1:?Usage: $0 <deck.pptx> [out_dir]}"
OUT="${2:-preview}"
mkdir -p "$OUT"

# Python with Pillow: the shared ICPC venv if it exists, else system python3.
PY="${PY:-$HOME/.icpc-venv/bin/python}"; [ -x "$PY" ] || PY=python3
# LibreOffice is "libreoffice" on Linux, "soffice" on macOS.
LO="$(command -v libreoffice || command -v soffice || echo /Applications/LibreOffice.app/Contents/MacOS/soffice)"

WORK="$(mktemp -d)"
trap 'rm -rf -- "$WORK"' EXIT
"$LO" "-env:UserInstallation=file://$WORK/profile" --headless --convert-to pdf --outdir "$WORK" "$PPTX"
PDF="$WORK/$(basename "${PPTX%.*}").pdf"
pdftoppm -png -r 130 "$PDF" "$WORK/slide"
cp -- "$PDF" "$WORK"/slide-*.png "$OUT/"

"$PY" - "$WORK" "$OUT" <<'EOF'
import sys, math
from pathlib import Path
from PIL import Image, ImageDraw

work, out = map(Path, sys.argv[1:])
slides = sorted(work.glob("slide-*.png"))
if not slides:
    raise SystemExit("No slides rendered")

cols = 4
rows = math.ceil(len(slides) / cols)
tw, th = 480, 270
pad = 12
sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad) + pad), (9, 18, 47))
draw = ImageDraw.Draw(sheet)

for idx, p in enumerate(slides):
    r, c = divmod(idx, cols)
    im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
    x, y = pad + c * (tw + pad), pad + r * (th + pad)
    sheet.paste(im, (x, y))
    # slide number at bottom-right, so it never hides the logo at top-left
    draw.rectangle([x + tw - 42, y + th - 28, x + tw - 6, y + th - 6], fill=(9, 18, 47))
    draw.text((x + tw - 36, y + th - 24), f"{idx+1:02d}", fill=(247, 197, 49))

dest = out / "contact_sheet.png"
sheet.save(dest, optimize=True)
print(f"Rendered {len(slides)} slides -> {dest}")
EOF
