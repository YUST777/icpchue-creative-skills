#!/usr/bin/env bash
# Convert a generated .pptx into PNG slide previews and a contact sheet for visual QA.
# Requires: libreoffice (soffice), pdftoppm, python3 + Pillow.
# Usage: ./render_preview.sh path/to/deck.pptx [output_dir]
set -euo pipefail

PPTX="${1:?Usage: $0 <deck.pptx> [out_dir]}"
OUT="${2:-preview}"
mkdir -p "$OUT"

libreoffice --headless --convert-to pdf --outdir "$OUT" "$PPTX"
PDF="$OUT/$(basename "${PPTX%.*}").pdf"
pdftoppm -png -r 130 "$PDF" "$OUT/slide"

python3 - "$OUT" <<'EOF'
import sys, math
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(sys.argv[1])
slides = sorted(out.glob("slide-*.png"))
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
    draw.rectangle([x + 6, y + 6, x + 42, y + 28], fill=(9, 18, 47))
    draw.text((x + 12, y + 10), f"{idx+1:02d}", fill=(247, 197, 49))

dest = out / "contact_sheet.png"
sheet.save(dest, optimize=True)
print(f"Rendered {len(slides)} slides -> {dest}")
EOF
