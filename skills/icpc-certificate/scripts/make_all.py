"""Generate every ICPC HUE certificate from a CSV roster (PDF + 600 DPI PNG)
plus one combined print-ready PDF.

CSV columns: name, role (optional line under name), text (contestant|coach|supervisor|general).

usage:
  python3 make_all.py roster.csv output_dir
  python3 make_all.py roster.csv output_dir --date "17 October 2026"
  python3 make_all.py roster.csv output_dir --only 7 23
"""
import argparse
import csv
import pathlib
import re
import sys

import pymupdf as fitz

from clean import (
    DEFAULT_DATE,
    DEFAULT_SIGNER_NAME,
    DEFAULT_SIGNER_TITLE,
    DEFAULT_TAGLINE,
    TEXTS,
    TITLE_FONTS,
    build,
    pdf_to_png,
    render,
)


def safe_filename(name):
    """Strip characters that break filenames on Windows/macOS/Linux."""
    return re.sub(r'[<>:"/\\|?*]+', "_", name).strip().rstrip(".")


def load_roster(path):
    """Load roster CSV. Columns: name, role (optional), text (contestant|coach|supervisor|general)."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for n, row in enumerate(reader, 1):
            name = (row.get("name") or "").strip()
            if not name:
                continue
            role = (row.get("role") or "").strip()
            preset = (row.get("text") or "general").strip().lower()
            if preset not in TEXTS:
                raise ValueError(
                    f"Row {n} ({name}): unknown text preset {preset!r}. Expected one of: {', '.join(sorted(TEXTS))}"
                )
            rows.append((n, name, role, TEXTS[preset]))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="Batch-generate ICPC HUE certificates from a CSV roster.")
    ap.add_argument("roster", help="Path to roster.csv (columns: name,role,text)")
    ap.add_argument("out_dir", help="Output directory (creates pdf/, png/, all-certificates.pdf)")
    ap.add_argument("--date", default=DEFAULT_DATE, help=f"Certificate date (default: {DEFAULT_DATE!r})")
    ap.add_argument("--only", type=int, nargs="+", help="1-based row numbers to regenerate (refreshes combined PDF)")
    ap.add_argument("--dpi", type=int, default=600, help="PNG DPI (default: 600)")
    ap.add_argument("--no-png", action="store_true", help="Skip 600 DPI PNG generation")
    ap.add_argument("--title-font", default=None, choices=sorted(TITLE_FONTS), help="Title display font")
    ap.add_argument("--signer-name", default=DEFAULT_SIGNER_NAME, help="Signer full name")
    ap.add_argument("--signer-title", default=DEFAULT_SIGNER_TITLE, help="Signer title line")
    ap.add_argument("--tagline", default=DEFAULT_TAGLINE, help="Bottom tagline above date/signature")
    ap.add_argument("--chrome", default=None, help="Path to Chrome/Chromium binary")
    args = ap.parse_args(argv)

    roster = load_roster(pathlib.Path(args.roster))
    if not roster:
        print("ERROR: roster CSV has no rows with a name.", file=sys.stderr)
        sys.exit(1)

    only = set(args.only) if args.only else None
    out = pathlib.Path(args.out_dir).resolve()
    pdf_dir = out / "pdf"
    png_dir = out / "png"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    if not args.no_png:
        png_dir.mkdir(parents=True, exist_ok=True)

    pdfs = []
    generated = 0
    for idx, (_, name, role, body) in enumerate(roster, 1):
        stem = f"{idx:02d} - {safe_filename(name)}"
        pdf_path = pdf_dir / f"{stem}.pdf"
        pdfs.append(pdf_path)
        if only and idx not in only:
            continue
        html_doc = build(
            name=name,
            date=args.date,
            role=role,
            body=body,
            title_font=args.title_font,
            signer_name=args.signer_name,
            signer_title=args.signer_title,
            tagline=args.tagline,
        )
        render(html_doc, pdf_path, chrome=args.chrome)
        if not args.no_png:
            pdf_to_png(pdf_path, png_dir / f"{stem}.png", dpi=args.dpi)
        generated += 1
        print("done", stem, flush=True)

    missing = [p for p in pdfs if not p.exists()]
    if missing:
        print(
            f"NOTE: skipped combined PDF because {len(missing)} per-person PDF(s) do not exist yet.",
            file=sys.stderr,
        )
        return

    merged = fitz.open()
    for p in pdfs:
        with fitz.open(p) as doc:
            merged.insert_pdf(doc)
    combined = out / "all-certificates.pdf"
    merged.save(combined, garbage=4, deflate=True)  # garbage=4 dedups shared logos/fonts
    merged.close()
    print(f"wrote {combined} ({len(pdfs)} pages, {generated} regenerated)")


if __name__ == "__main__":
    main()
