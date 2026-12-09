"""ICPC HUE Certificate of Appreciation — vector A4 landscape generator.

Whole page is one SVG in millimetres (viewBox 297 x 210), rendered to a
print-ready vector PDF via headless Chrome/Chromium and optionally rasterized
to a high-DPI PNG via pdftoppm.

usage:
  python3 clean.py "Full Name" out.pdf
  python3 clean.py "Full Name" out.pdf --date "17 October 2026" --role "Contestant · Team Horus" --text contestant --png out.png
"""
import argparse
import glob
import html as html_lib
import os
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
FONTS_DIR = ASSETS / "fonts"

NAVY, BLUE, YELLOW, BG = "#0d2c6e", "#1a6fe0", "#ffcb2b", "#f7f8f9"

DEFAULT_SIGNER_NAME = "Prof. Dr. Hossam El-Din Mostafa"
DEFAULT_SIGNER_TITLE = "Dean, Faculty of Artificial Intelligence"
DEFAULT_TAGLINE = "Building problem solvers. Inspiring the next generation."
DEFAULT_DATE = "17 October 2026"

# title font: (font-family, font-size, outline thickening, vertical stretch)
# Graduate + a thick bevel-join outline recreates the heavy college/varsity block look.
TITLE_FONTS = {
    "Graduate":        ("Graduate", 27.5, 1.5, 1.16),
    "Alfa Slab One":   ("Alfa Slab One", 27.5, 0.3, 1.10),
    "Bevan":           ("Bevan", 21.5, 0.25, 1.22),
    "Ultra":           ("Ultra", 26, 0.2, 1.12),
    "Holtwood One SC": ("Holtwood One SC", 22, 0.2, 1.18),
}

CONTESTANT_TEXT = (
    ("In recognition of your dedication, contribution, and support to the ICPC HUE Community, and",
     "your participation in the ECPC 2026 qualifications, proudly representing Horus University."),
    ("Your passion for problem solving, your perseverance through every challenge, and your spirit on",
     "the road to the ICPC make our community proud."),
)

COACH_TEXT = (
    ("In appreciation of your guidance, coaching, and continuous support to the ICPC HUE Community",
     "and its teams in the ECPC 2026 qualifications, proudly representing Horus University."),
    ("Your dedication to building problem solvers and your commitment on the road to the ICPC",
     "make our community proud."),
)

SUPERVISOR_TEXT = (
    ("In appreciation of your supervision and continuous support to the ICPC HUE Community",
     "and its teams in the ECPC 2026 qualifications, proudly representing Horus University."),
    ("Your belief in our students and your support for problem solving at Horus University",
     "make our community proud."),
)

GENERAL_TEXT = (
    ("In recognition of your dedication, contribution, and support to the ICPC HUE Community",
     "during the 2025/2026 season, proudly representing Horus University."),
    ("Your passion for problem solving, your perseverance through every challenge, and your spirit on",
     "the road to the ICPC make our community proud."),
)

TEXTS = {
    "contestant": CONTESTANT_TEXT,
    "coach": COACH_TEXT,
    "supervisor": SUPERVISOR_TEXT,
    "general": GENERAL_TEXT,
}


def find_chrome(explicit=None):
    """Locate Chrome or Chromium binary for headless PDF printing."""
    candidates = []
    if explicit:
        candidates.append(explicit)
    if os.environ.get("CHROME"):
        candidates.append(os.environ["CHROME"])

    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            candidates.append(found)

    candidates.extend([
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ])

    home = str(pathlib.Path.home())
    for pattern in (
        f"{home}/.cache/ms-playwright/chromium*/chrome-linux/chrome",
        f"{home}/.cache/ms-playwright/chromium_headless_shell*/chrome-linux/headless_shell",
        f"{home}/.cache/puppeteer/chrome/*/chrome-linux64/chrome",
    ):
        candidates.extend(sorted(glob.glob(pattern), reverse=True))

    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise RuntimeError(
        "Google Chrome or Chromium not found. Install Chrome/Chromium or set CHROME=/path/to/chrome."
    )


def brush_svg(w=620, h=86, seed=4):
    """Dry-brush stroke: a solid core plus many ragged horizontal bristle streaks."""
    rnd = random.Random(seed)
    parts = []
    top, bot = [], []
    n = 40
    for i in range(n + 1):
        x = 30 + (w - 60) * i / n
        top.append((x, 16 + rnd.uniform(-3, 3)))
        bot.append((x, h - 16 + rnd.uniform(-3, 3)))
    pts = top + [(w - 8, h * 0.55)] + bot[::-1] + [(14, h * 0.45)]
    parts.append(f'<polygon fill="{YELLOW}" points="%s"/>' % " ".join(f"{x:.1f},{y:.1f}" for x, y in pts))
    for _ in range(70):
        y = rnd.uniform(8, h - 8)
        th = rnd.uniform(1.2, 4.5)
        edge = min(y - 8, h - 8 - y)  # outer streaks are shorter -> ragged silhouette
        x0 = rnd.uniform(0, 70) + (25 if edge < 8 else 0) * rnd.random()
        x1 = w - rnd.uniform(0, 70) - (25 if edge < 8 else 0) * rnd.random()
        parts.append(
            f'<path d="M{x0:.1f},{y:.1f} L{x1:.1f},{y + rnd.uniform(-2, 2):.1f}" stroke="{YELLOW}" '
            f'stroke-width="{th:.1f}" stroke-linecap="round" opacity="{rnd.uniform(0.75, 1):.2f}"/>'
        )
    for _ in range(14):
        y = rnd.uniform(20, h - 20)
        x0 = rnd.uniform(40, w - 200)
        parts.append(
            f'<path d="M{x0:.1f},{y:.1f} l{rnd.uniform(40, 160):.1f},{rnd.uniform(-1, 1):.1f}" stroke="#ffe58a" '
            f'stroke-width="{rnd.uniform(0.6, 1.6):.1f}" stroke-linecap="round" opacity=".7"/>'
        )
    return f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none">' + "".join(parts) + "</svg>"


def render(html_doc, out_pdf, chrome=None):
    """Render HTML certificate to an A4 landscape vector PDF via headless Chrome."""
    out_path = pathlib.Path(out_pdf).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    chrome_bin = find_chrome(chrome)
    with tempfile.TemporaryDirectory(prefix="icpc-cert-") as tmp:
        src = pathlib.Path(tmp) / "cert.html"
        src.write_text(html_doc, encoding="utf-8")
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--allow-file-access-from-files",
            "--virtual-time-budget=8000",
            f"--print-to-pdf={out_path}",
            src.as_uri(),
        ]
        if os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


def torn_corner():
    """Blue grid corner with a ragged paper-tear edge and white fibre fringe."""
    rnd = random.Random(21)
    a, b = (297, 163), (250, 210)  # where the tear meets right / bottom edge
    ctrl = (268, 196)              # slight bow toward the corner
    pts = []
    n = 90
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * ctrl[0] + t * t * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * ctrl[1] + t * t * b[1]
        big = rnd.random() < 0.12
        j = rnd.uniform(-1.6, 1.6) if big else rnd.uniform(-0.45, 0.45)
        pts.append((x - j, y - j))
    edge = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    fringe = " ".join(f"{x - rnd.uniform(0.3, 1.1):.2f},{y - rnd.uniform(0.3, 1.1):.2f}" for x, y in pts)
    return f"""
  <defs>
    <pattern id="grid" width="3.2" height="3.2" patternUnits="userSpaceOnUse">
      <path d="M3.2 0 L0 0 0 3.2" fill="none" stroke="rgba(255,255,255,.22)" stroke-width=".18"/></pattern>
    <clipPath id="page"><rect x="5.5" y="5.5" width="286" height="199"/></clipPath>
  </defs>
  <g clip-path="url(#page)">
    <polygon points="{fringe} 297,210 297,163" fill="#ffffff"/>
    <polygon points="{edge} 297,210" fill="{BLUE}"/>
    <polygon points="{edge} 297,210" fill="url(#grid)"/>
  </g>
  <g stroke-linecap="round">
    <line x1="258.5" y1="195.5" x2="282" y2="180.5" stroke="{YELLOW}" stroke-width="1.6"/>
    <line x1="263.5" y1="186" x2="275" y2="179" stroke="{YELLOW}" stroke-width=".8"/>
    <line x1="274" y1="179.5" x2="286" y2="172" stroke="{BLUE}" stroke-width="1.6"/>
  </g>"""


def burst(x, flip=False):
    s = f'transform="translate({x} 64) scale({-1 if flip else 1} 1)"'
    return f"""<g {s} stroke-linecap="round" stroke-width="1.2">
    <line x1="0" y1="3" x2="9" y2="5.6" stroke="{YELLOW}"/>
    <line x1="-1" y1="9.4" x2="9" y2="8.8" stroke="{BLUE}"/>
    <line x1="1" y1="16" x2="8" y2="12" stroke="{YELLOW}"/></g>"""


def ticks(x, right=False):
    if right:
        return (
            f'<polygon points="{x},125 {x+2.6},121.6 {x+4.4},121.6 {x+1.8},125" fill="{BLUE}"/>'
            f'<polygon points="{x+4},125 {x+6.6},121.6 {x+8.6},121.6 {x+6},125" fill="{YELLOW}"/>'
        )
    return (
        f'<polygon points="{x},121.6 {x+2},121.6 {x+4.6},125 {x+2.6},125" fill="{YELLOW}"/>'
        f'<polygon points="{x+3.6},121.6 {x+5.4},121.6 {x+8},125 {x+6.2},125" fill="{BLUE}"/>'
    )


def logo_row(cy=17.0, gap=4.5, margin=12.0, assets_dir=ASSETS):
    """Community logo in the top-left corner; college + university logos in the
    top-right corner separated by a thin divider. All share one centre line."""
    from PIL import Image

    def img(filename, h, x):
        p = assets_dir / filename
        w0, h0 = Image.open(p).size
        w = h * w0 / h0
        href = html_lib.escape(p.as_uri(), quote=True)
        return w, f'<image href="{href}" x="{x:.2f}" y="{cy - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}"/>'

    out = [img("logo-icpc-hue.png", 13.0, margin)[1]]

    # right group, laid out from the right edge inward: HUE | divider | AI faculty
    right = 297 - margin
    w_hue, _ = img("logo-hue.png", 9.4, 0)
    x_hue = right - w_hue
    out.append(img("logo-hue.png", 9.4, x_hue)[1])
    x_line = x_hue - gap
    out.append(
        f'<line x1="{x_line:.2f}" y1="{cy - 5}" x2="{x_line:.2f}" y2="{cy + 5}" '
        f'stroke="{NAVY}" stroke-opacity=".3" stroke-width=".3"/>'
    )
    w_ai, _ = img("logo-ai-faculty.png", 12.6, 0)
    out.append(img("logo-ai-faculty.png", 12.6, x_line - gap - w_ai)[1])
    return "\n  ".join(out)


def name_size(name, max_w=146.0, size=15.0):
    """Largest Kaushan Script size (mm) that keeps the name inside the name line."""
    from PIL import ImageFont

    f = ImageFont.truetype(str(FONTS_DIR / "KaushanScript-Regular.ttf"), 1000)
    w = f.getlength(name) / 1000 * size
    return size if w <= max_w else size * max_w / w


def build(
    name="",
    date="",
    role="",
    body=CONTESTANT_TEXT,
    title_font=None,
    signer_name=DEFAULT_SIGNER_NAME,
    signer_title=DEFAULT_SIGNER_TITLE,
    tagline=DEFAULT_TAGLINE,
):
    font_key = title_font or os.environ.get("TITLE_FONT", "Graduate")
    if font_key not in TITLE_FONTS:
        raise ValueError(f"Unknown title font {font_key!r}. Choose from: {', '.join(TITLE_FONTS)}")
    title = TITLE_FONTS[font_key]

    esc = html_lib.escape
    (b1, b2), (b3, b4) = body
    nsize = name_size(name) if name else 15.0
    role_svg = (
        f'<text x="148.5" y="130.6" text-anchor="middle" font-weight="700" font-size="3.3" '
        f'letter-spacing="1.1" fill="{BLUE}">{esc(role.upper())}</text>'
        if role
        else ""
    )
    title_link = (
        ""
        if title[0] == "Graduate"
        else f'<link href="https://fonts.googleapis.com/css2?family={title[0].replace(" ", "+")}&display=block" rel="stylesheet">'
    )
    brush = brush_svg(seed=4).replace(
        '<svg viewBox="0 0 620 86" preserveAspectRatio="none">',
        '<svg x="84" y="62.5" width="132" height="19" viewBox="0 0 620 86" preserveAspectRatio="none">',
    )

    def font_uri(fname):
        return (FONTS_DIR / fname).as_uri()

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
{title_link}
<style>
@font-face {{ font-family: Montserrat; font-weight: 500; src: url('{font_uri("Montserrat-Medium.ttf")}'); }}
@font-face {{ font-family: Montserrat; font-weight: 600; src: url('{font_uri("Montserrat-SemiBold.ttf")}'); }}
@font-face {{ font-family: Montserrat; font-weight: 700; src: url('{font_uri("Montserrat-Bold.ttf")}'); }}
@font-face {{ font-family: Montserrat; font-weight: 800; src: url('{font_uri("Montserrat-ExtraBold.ttf")}'); }}
@font-face {{ font-family: Graduate; src: url('{font_uri("Graduate-Regular.ttf")}'); }}
@font-face {{ font-family: 'Kaushan Script'; src: url('{font_uri("KaushanScript-Regular.ttf")}'); }}
</style>
<style>
@page {{ size: 297mm 210mm; margin: 0; }}
html, body {{ margin: 0; width: 297mm; height: 210mm; background: {BG}; }}
body {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
svg.page {{ display: block; width: 297mm; height: 210mm; }}
</style></head><body>
<!-- forces the web fonts to load before print (SVG text alone doesn't trigger it) -->
<div style="position:absolute; left:-9999px; top:0">
  <span style="font-family:'{title[0]}'">A</span><span style="font-family:'Kaushan Script'">A</span>
  <span style="font-family:Montserrat; font-weight:500">A</span><span style="font-family:Montserrat; font-weight:600">A</span>
  <span style="font-family:Montserrat; font-weight:700">A</span><span style="font-family:Montserrat; font-weight:800">A</span></div>
<svg class="page" viewBox="0 0 297 210" xmlns="http://www.w3.org/2000/svg" font-family="Montserrat">
  <rect width="297" height="210" fill="{BG}"/>
  {torn_corner()}
  <rect x="5.5" y="5.5" width="286" height="199" fill="none" stroke="{BLUE}" stroke-width=".9"/>

  <!-- logos: community top-left; college | university top-right -->
  {logo_row()}

  <!-- title -->
  <g transform="translate(0 63) scale(1 {title[3]}) translate(0 -63)">
    <text x="148.5" y="63" text-anchor="middle" font-family="'{title[0]}'" font-size="{title[1]}"
          textLength="184" lengthAdjust="spacingAndGlyphs"
          fill="{NAVY}" stroke="{NAVY}" stroke-width="{title[2]}" stroke-linejoin="round">CERTIFICATE</text>
  </g>

  <!-- brush banner -->
  <g transform="rotate(-1.2 150 72)">
    {brush}
    <text x="151" y="75.3" text-anchor="middle" font-weight="800" font-size="8.2" letter-spacing="2.1" fill="{NAVY}">OF APPRECIATION</text>
  </g>
  {burst(69)}{burst(232, flip=True)}

  <text x="148.5" y="95.6" text-anchor="middle" font-weight="700" font-size="4.6" letter-spacing="1.75" fill="{NAVY}">PROUDLY PRESENTED TO</text>

  <!-- name -->
  <text x="148.5" y="118.5" text-anchor="middle" font-family="'Kaushan Script'" font-size="{nsize:.2f}" fill="{BLUE}">{esc(name)}</text>
  {ticks(59.5)}<line x1="72" y1="123.3" x2="225" y2="123.3" stroke="{NAVY}" stroke-width=".4"/>{ticks(227, right=True)}

  <g text-anchor="middle" font-weight="500" font-size="4.45" fill="{NAVY}">
    <text x="148.5" y="140">{esc(b1)}</text>
    <text x="148.5" y="147">{esc(b2)}</text>
    <text x="148.5" y="155.6">{esc(b3)}</text>
    <text x="148.5" y="162.6">{esc(b4)}</text>
  </g>
  {role_svg}
  <text x="148.5" y="171.6" text-anchor="middle" font-weight="500" font-size="3.55" letter-spacing=".75" fill="{NAVY}">{esc(tagline)}</text>

  <!-- date / signature -->
  <text x="85" y="185" text-anchor="middle" font-weight="600" font-size="4.3" fill="{NAVY}">{esc(date)}</text>
  <line x1="52.5" y1="188" x2="57" y2="188" stroke="{YELLOW}" stroke-width=".8"/>
  <line x1="58.5" y1="188" x2="112" y2="188" stroke="{NAVY}" stroke-width=".4"/>
  <text x="84" y="194" text-anchor="middle" font-weight="600" font-size="3" letter-spacing="1.3" fill="{NAVY}">DATE</text>

  <line x1="184.5" y1="188" x2="239" y2="188" stroke="{NAVY}" stroke-width=".4"/>
  <line x1="240.5" y1="188" x2="245" y2="188" stroke="{YELLOW}" stroke-width=".8"/>
  <!-- left blank for the signer's real signature -->
  <text x="211.75" y="194" text-anchor="middle" font-weight="700" font-size="3.5" letter-spacing=".25" fill="{NAVY}">{esc(signer_name)}</text>
  <text x="211.75" y="198.6" text-anchor="middle" font-weight="500" font-size="2.75" letter-spacing=".35" fill="{NAVY}" fill-opacity=".8">{esc(signer_title)}</text>

  <!-- bottom-left stripes -->
  <polygon points="10,196.3 15,190.3 19.6,190.3 14.6,196.3" fill="{YELLOW}"/>
  <polygon points="17,196.3 22,190.3 26.6,190.3 21.6,196.3" fill="{YELLOW}"/>
  <polygon points="24,196.3 29,190.3 33.6,190.3 28.6,196.3" fill="{BLUE}"/>
</svg></body></html>"""


def pdf_to_png(pdf_path, png_path, dpi=600):
    """Rasterize a single-page PDF to PNG using pdftoppm."""
    png_path = pathlib.Path(png_path).resolve()
    png_path.parent.mkdir(parents=True, exist_ok=True)
    stem = png_path.with_suffix("")
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(stem)],
        check=True,
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate one ICPC HUE Certificate of Appreciation.")
    ap.add_argument("name", help="Recipient full name")
    ap.add_argument("out_pdf", help="Output PDF path")
    ap.add_argument("--date", default=DEFAULT_DATE, help=f"Certificate date (default: {DEFAULT_DATE!r})")
    ap.add_argument("--role", default="", help="Optional role/team line below the name")
    ap.add_argument("--text", default="contestant", choices=sorted(TEXTS), help="Paragraph preset")
    ap.add_argument("--title-font", default=None, choices=sorted(TITLE_FONTS), help="Title display font")
    ap.add_argument("--signer-name", default=DEFAULT_SIGNER_NAME, help="Signer full name")
    ap.add_argument("--signer-title", default=DEFAULT_SIGNER_TITLE, help="Signer title line")
    ap.add_argument("--tagline", default=DEFAULT_TAGLINE, help="Bottom tagline above date/signature")
    ap.add_argument("--png", default=None, help="Optional output PNG path (rendered via pdftoppm)")
    ap.add_argument("--dpi", type=int, default=600, help="PNG DPI when --png is given (default: 600)")
    ap.add_argument("--chrome", default=None, help="Path to Chrome/Chromium binary")
    ap.add_argument("--html-only", default=None, help="Write the generated HTML to this path instead of calling Chrome")
    args = ap.parse_args(argv)

    html_doc = build(
        name=args.name,
        date=args.date,
        role=args.role,
        body=TEXTS[args.text],
        title_font=args.title_font,
        signer_name=args.signer_name,
        signer_title=args.signer_title,
        tagline=args.tagline,
    )
    if args.html_only:
        p = pathlib.Path(args.html_only)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html_doc, encoding="utf-8")
        print("wrote", p)
        return

    render(html_doc, args.out_pdf, chrome=args.chrome)
    print("wrote", args.out_pdf)
    if args.png:
        pdf_to_png(args.out_pdf, args.png, dpi=args.dpi)
        print("wrote", args.png)


if __name__ == "__main__":
    main()
