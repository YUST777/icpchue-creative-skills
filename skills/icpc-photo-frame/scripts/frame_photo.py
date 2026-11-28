#!/usr/bin/env python3
"""Apply the official ICPC HUE Season 2026/2027 blue frame overlay to event photos.

Reconstructed mathematically from the Oct 2026 Orientation Day photo set:
  - Top & bottom Royal Deep Blue (#0A3396) power-law gradient scrims
  - Top-left: Faculty of AI circular emblem
  - Top-right: Horus University (HUE) white mark
  - Bottom-left: ICPC HUE Eye of Horus badge | ICPC HUE / Horus University - Egypt
  - Bottom-right (optional): Signal Yellow (#F8C828) uppercase title + white rule + subtitle

Works automatically on Landscape, Portrait, and Square photos with EXIF auto-rotation.

Usage:
  # Single photo (clean event frame, no bottom-right badge)
  python3 frame_photo.py raw.jpg framed.jpg

  # Single photo with award / category badge
  python3 frame_photo.py raw.jpg framed.jpg --badge-title "1ST PLACE" --badge-sub "Team 2MA"

  # Batch-frame an entire folder
  python3 frame_photo.py raw_dir/ framed_dir/

  # Batch-frame a folder using a CSV for per-photo badges (columns: filename,badge_title,badge_sub)
  python3 frame_photo.py raw_dir/ framed_dir/ --csv badges.csv
"""
from __future__ import annotations

import argparse
import csv
from math import gcd
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFile, ImageFilter, ImageFont, ImageOps

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR.parent / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
FONT_FILES = {
    800: "Montserrat-ExtraBold.ttf",
    700: "Montserrat-Bold.ttf",
    600: "Montserrat-SemiBold.ttf",
    500: "Montserrat-Medium.ttf",
}

# Official Season 2026/2027 ICPC HUE Blue Frame parameters
BLUE_RGB = (10, 51, 150)          # #0A3396 — solved to <0.3% error from Oct 2026 set
YELLOW_RGBA = (248, 200, 40, 255) # #F8C828 — Signal Yellow badge title
WHITE_RGBA = (255, 255, 255, 255)
SUB_RGBA = (232, 240, 255, 238)
DIVIDER_RGBA = (255, 255, 255, 215)
SHADOW_RGBA = (4, 18, 56, 125)

TOP_HEIGHT_FRAC = 0.225
TOP_POWER = 1.65
TOP_MAX_ALPHA = 192  # ~75.3% opacity at top edge

BOT_HEIGHT_FRAC = 0.340
BOT_POWER = 1.60
BOT_MAX_ALPHA = 234  # ~91.8% opacity at bottom edge

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def _load_font(fonts_dir: Path, size: int, weight: int) -> ImageFont.FreeTypeFont:
    fname = FONT_FILES.get(weight, "Montserrat-Bold.ttf")
    path = fonts_dir / fname if (fonts_dir / fname).exists() else fonts_dir
    if path.is_dir():
        path = path / "Montserrat-Bold.ttf"
    return ImageFont.truetype(str(path), max(10, int(round(size))))


def _resize_by_height(im: Image.Image, target_h: int) -> Image.Image:
    target_h = max(1, int(round(target_h)))
    w, h = im.size
    target_w = max(1, int(round(w * (target_h / h))))
    return im.resize((target_w, target_h), Image.Resampling.LANCZOS)


def _paste_with_shadow(
    canvas: Image.Image,
    logo: Image.Image,
    xy: tuple[int, int],
    shadow_alpha: int = 85,
    blur_radius: float = 4.0,
) -> None:
    if shadow_alpha > 0 and blur_radius > 0:
        alpha = logo.getchannel("A")
        sh = Image.new("RGBA", logo.size, (4, 18, 56, 0))
        scaled_a = alpha.point(lambda p: int(p * shadow_alpha / 255))
        sh.putalpha(scaled_a)
        pad = int(blur_radius * 3) + 2
        sh_padded = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), (0, 0, 0, 0))
        sh_padded.paste(sh, (pad, pad))
        sh_padded = sh_padded.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        canvas.alpha_composite(sh_padded, (xy[0] - pad, xy[1] - pad + max(1, int(blur_radius * 0.4))))
    canvas.alpha_composite(logo, xy)


def _draw_text_shadow(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    anchor: str = "la",
    shadow_offset: int = 2,
) -> None:
    if shadow_offset > 0:
        draw.text((xy[0], xy[1] + shadow_offset), text, font=font, fill=SHADOW_RGBA, anchor=anchor)
    draw.text(xy, text, font=font, fill=fill, anchor=anchor)


def _compose_photo(
    image: Image.Image,
    aspect: tuple[int, int] | None,
    keep_box: tuple[int, int, int, int] | None,
) -> Image.Image:
    if keep_box is not None:
        left, top, right, bottom = keep_box
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            raise ValueError("keep box is outside the EXIF-oriented photo")
        if aspect is None:
            raise ValueError("keep box requires an output aspect ratio")
    if aspect is None:
        return image

    ratio_w, ratio_h = aspect
    width, height = image.size
    if width * ratio_h == height * ratio_w:
        return image

    scale = min(width // ratio_w, height // ratio_h)
    crop_w, crop_h = scale * ratio_w, scale * ratio_h
    if keep_box is not None and crop_w >= right - left and crop_h >= bottom - top:
        x = min(max(0, (left + right - crop_w) // 2), width - crop_w)
        y = min(max(0, (top + bottom - crop_h) // 2), height - crop_h)
        return image.crop((x, y, x + crop_w, y + crop_h))

    # Subject too wide/tall for the ratio: keep the whole photo, fill the gap with a blurred, darkened copy of it.
    scale = max((width + ratio_w - 1) // ratio_w, (height + ratio_h - 1) // ratio_h)
    canvas_w, canvas_h = scale * ratio_w, scale * ratio_h
    small = ImageOps.fit(image.convert("RGB"), (max(1, canvas_w // 8), max(1, canvas_h // 8)))
    bg = small.filter(ImageFilter.GaussianBlur(6)).resize((canvas_w, canvas_h), Image.Resampling.BICUBIC)
    bg = Image.blend(bg, Image.new("RGB", bg.size, BLUE_RGB), 0.35)
    canvas = bg.convert("RGBA")
    canvas.alpha_composite(image, ((canvas_w - width) // 2, (canvas_h - height) // 2))
    return canvas


def frame_image(
    im: Image.Image,
    brand_title: str = "ICPC HUE",
    brand_sub: str = "Horus University – Egypt",
    badge_title: str = "",
    badge_sub: str = "",
    show_ai_logo: bool = True,
    show_hue_logo: bool = True,
    max_dim: int = 0,
    assets_dir: Path = ASSETS_DIR,
    fonts_dir: Path = FONTS_DIR,
    blue_rgb: tuple[int, int, int] = BLUE_RGB,
    top_height_frac: float = TOP_HEIGHT_FRAC,
    top_power: float = TOP_POWER,
    top_max_alpha: int = TOP_MAX_ALPHA,
    bot_height_frac: float = BOT_HEIGHT_FRAC,
    bot_power: float = BOT_POWER,
    bot_max_alpha: int = BOT_MAX_ALPHA,
    aspect: tuple[int, int] | None = None,
    keep_box: tuple[int, int, int, int] | None = None,
) -> Image.Image:
    im = ImageOps.exif_transpose(im).convert("RGBA")
    im = _compose_photo(im, aspect, keep_box)

    if max_dim and max(im.size) > max_dim:
        scale = max_dim / max(im.size)
        size = (max(1, round(im.width * scale)), max(1, round(im.height * scale)))
        if aspect is not None:
            units = max_dim // max(aspect)
            if units:
                size = aspect[0] * units, aspect[1] * units
        im = im.resize(size, Image.Resampling.LANCZOS)

    W, H = im.size
    # Adaptive scale unit matching both landscape (3:2 / 16:9) & portrait (9:16 / 2:3)
    u = min(0.065 * H, 0.058 * W)
    if H > 1.15 * W:  # portrait: width-bound unit makes logos too small on phones, so 1.4x
        u *= 1.4

    # 1. Top & bottom Royal Deep Blue (#0A3396) gradient scrims
    scrim = np.zeros((H, W, 4), dtype=np.uint8)
    scrim[:, :, 0] = blue_rgb[0]
    scrim[:, :, 1] = blue_rgb[1]
    scrim[:, :, 2] = blue_rgb[2]

    if top_height_frac > 0 and top_max_alpha > 0:
        top_h = max(1, int(round(H * top_height_frac)))
        t_top = np.linspace(1.0, 0.0, top_h, dtype=np.float32)
        alpha_top = np.clip(np.round(top_max_alpha * (t_top ** top_power)), 0, 255).astype(np.uint8)
        scrim[:top_h, :, 3] = np.maximum(scrim[:top_h, :, 3], alpha_top[:, None])

    if bot_height_frac > 0 and bot_max_alpha > 0:
        bot_h = max(1, int(round(H * bot_height_frac)))
        t_bot = np.linspace(0.0, 1.0, bot_h, dtype=np.float32)
        alpha_bot = np.clip(np.round(bot_max_alpha * (t_bot ** bot_power)), 0, 255).astype(np.uint8)
        scrim[H - bot_h :, :, 3] = np.maximum(scrim[H - bot_h :, :, 3], alpha_bot[:, None])

    out = Image.alpha_composite(im, Image.fromarray(scrim, "RGBA"))

    pad_x = int(round(0.69 * u))
    pad_y = int(round(0.64 * u))
    blur_r = max(1.5, 0.06 * u)

    # 2. Top-left: Faculty of AI emblem
    ai_path = assets_dir / "logo-ai-faculty.png"
    if show_ai_logo and ai_path.exists():
        with Image.open(ai_path) as raw_ai:
            ai_logo = _resize_by_height(raw_ai.convert("RGBA"), int(round(1.03 * u)))
        _paste_with_shadow(out, ai_logo, (pad_x, pad_y), shadow_alpha=95, blur_radius=blur_r)

    # 3. Top-right: HUE white university logo
    hue_path = assets_dir / "logo-hue-white.png"
    if show_hue_logo and hue_path.exists():
        with Image.open(hue_path) as raw_hue:
            hue_logo = _resize_by_height(raw_hue.convert("RGBA"), int(round(0.92 * u)))
        _paste_with_shadow(
            out,
            hue_logo,
            (W - pad_x - hue_logo.width, pad_y + int(round(0.04 * u))),
            shadow_alpha=95,
            blur_radius=blur_r,
        )

    draw = ImageDraw.Draw(out)
    sh_off = max(1, int(round(0.03 * u)))

    # 4. Bottom-left: ICPC HUE Eye of Horus badge + vertical white rule + wordmark
    icpc_path = assets_dir / "logo-icpc-hue.png"
    lockup_h = int(round(0.95 * u))
    lockup_y0 = H - pad_y - lockup_h
    lockup_yc = lockup_y0 + lockup_h / 2.0

    cur_x = pad_x
    if icpc_path.exists():
        with Image.open(icpc_path) as raw_icpc:
            icpc_logo = _resize_by_height(raw_icpc.convert("RGBA"), int(round(0.92 * u)))
        logo_y = int(round(lockup_yc - icpc_logo.height / 2.0))
        _paste_with_shadow(out, icpc_logo, (cur_x, logo_y), shadow_alpha=90, blur_radius=blur_r)
        cur_x += icpc_logo.width + int(round(0.32 * u))

    # Vertical divider line
    div_w = max(2, int(round(0.032 * u)))
    div_y0 = int(round(lockup_yc - 0.47 * u))
    div_y1 = int(round(lockup_yc + 0.47 * u))
    draw.rectangle([cur_x, div_y0, cur_x + div_w - 1, div_y1], fill=DIVIDER_RGBA)
    cur_x += div_w + int(round(0.30 * u))

    # Wordmark + subtitle
    f_brand = _load_font(fonts_dir, 0.44 * u, 700)
    f_sub = _load_font(fonts_dir, 0.245 * u, 500)
    _draw_text_shadow(
        draw,
        (cur_x, lockup_yc - 0.16 * u),
        brand_title,
        font=f_brand,
        fill=WHITE_RGBA,
        anchor="lm",
        shadow_offset=sh_off,
    )
    if brand_sub:
        _draw_text_shadow(
            draw,
            (cur_x, lockup_yc + 0.28 * u),
            brand_sub,
            font=f_sub,
            fill=SUB_RGBA,
            anchor="lm",
            shadow_offset=sh_off,
        )

    # 5. Bottom-right (optional): Signal Yellow title + horizontal white rule + subtitle
    if badge_title or badge_sub:
        f_btitle = _load_font(fonts_dir, 0.44 * u, 800)
        f_bsub = _load_font(fonts_dir, 0.285 * u, 600)

        t_txt = badge_title.upper()
        t_box = draw.textbbox((0, 0), t_txt, font=f_btitle) if t_txt else (0, 0, 0, 0)
        s_box = draw.textbbox((0, 0), badge_sub, font=f_bsub) if badge_sub else (0, 0, 0, 0)
        t_w = t_box[2] - t_box[0]
        s_w = s_box[2] - s_box[0]

        rule_w = max(t_w, s_w) + int(round(0.75 * u))
        rule_x1 = W - pad_x
        rule_x0 = rule_x1 - rule_w
        cx = (rule_x0 + rule_x1) / 2.0

        rule_y = int(round(lockup_yc + 0.04 * u))
        rule_h = max(1, int(round(0.028 * u)))

        if t_txt:
            _draw_text_shadow(
                draw,
                (cx, rule_y - 0.32 * u),
                t_txt,
                font=f_btitle,
                fill=YELLOW_RGBA,
                anchor="mm",
                shadow_offset=sh_off,
            )
        if t_txt and badge_sub:
            draw.rectangle([rule_x0, rule_y, rule_x1, rule_y + rule_h - 1], fill=DIVIDER_RGBA)
        if badge_sub:
            _draw_text_shadow(
                draw,
                (cx, rule_y + 0.30 * u),
                badge_sub,
                font=f_bsub,
                fill=WHITE_RGBA,
                anchor="mm",
                shadow_offset=sh_off,
            )

    return out.convert("RGB")


def _save_image(im: Image.Image, dst: Path, quality: int) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    ext = dst.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        # optimize=True needs the whole encoded image in one block, or Pillow raises "broken data stream".
        ImageFile.MAXBLOCK = max(ImageFile.MAXBLOCK, im.width * im.height * 4)
        im.save(dst, quality=quality, subsampling=0, optimize=True)
    elif ext == ".webp":
        im.save(dst, quality=quality, method=6)
    else:
        im.save(dst)


def _load_photo_csv(csv_path: Path) -> dict[str, dict[str, str]]:
    mapping: dict[str, dict[str, str]] = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = (row.get("filename") or "").strip()
            if name:
                mapping[name] = {
                    key: (row.get(key) or "").strip() for key in ("badge_title", "badge_sub", "aspect", "keep_box")
                }
    return mapping


def _aspect_ratio(value: str) -> tuple[int, int] | None:
    if not value:
        return None
    try:
        width, height = map(int, value.split(":"))
        if width <= 0 or height <= 0:
            raise ValueError
    except ValueError:
        raise ValueError("aspect ratio must be positive WIDTH:HEIGHT, such as 4:5") from None
    common = gcd(width, height)
    return width // common, height // common


def _keep_box(value: str) -> tuple[int, int, int, int] | None:
    if not value:
        return None
    try:
        left, top, right, bottom = map(int, value.split(","))
        return left, top, right, bottom
    except ValueError:
        raise ValueError("keep box must be LEFT,TOP,RIGHT,BOTTOM in pixels") from None


def main() -> None:
    p = argparse.ArgumentParser(description="Apply the ICPC HUE blue photo frame to one image or a folder.")
    p.add_argument("src", type=Path, help="Input image file or directory")
    p.add_argument("dst", type=Path, help="Output image file or directory")
    p.add_argument("--badge-title", default="", help='Optional bottom-right yellow title (e.g. "1ST PLACE", "CERTIFICATES")')
    p.add_argument("--badge-sub", default="", help='Optional bottom-right white subtitle (e.g. "Team 2MA", "ECPC 2026 Qualifications")')
    p.add_argument("--csv", type=Path, default=None, help="Per-photo CSV with columns filename,badge_title,badge_sub,aspect,keep_box")
    p.add_argument("--aspect", default="", help="Target width:height, for example 4:5. Pads when a safe crop is unavailable.")
    p.add_argument("--keep-box", default="", help="Subject bounds LEFT,TOP,RIGHT,BOTTOM in EXIF-oriented pixels")
    p.add_argument("--brand-title", default="ICPC HUE", help="Bottom-left brand title (default: ICPC HUE)")
    p.add_argument("--brand-sub", default="Horus University – Egypt", help="Bottom-left subtitle")
    p.add_argument("--no-ai-logo", action="store_true", help="Omit top-left Faculty of AI emblem")
    p.add_argument("--no-hue-logo", action="store_true", help="Omit top-right HUE university logo")
    p.add_argument("--max-dim", type=int, default=0, help="Optional max width/height in pixels (e.g. 1400 for social web)")
    p.add_argument("--quality", type=int, default=94, help="Output JPEG/WebP quality (default: 94)")
    p.add_argument("--assets", type=Path, default=ASSETS_DIR, help="Path to brand assets folder")
    p.add_argument("--fonts", type=Path, default=FONTS_DIR, help="Path to Montserrat TTF folder")
    args = p.parse_args()

    settings = _load_photo_csv(args.csv) if args.csv else {}
    batch = args.src.is_dir()
    if batch:
        files = sorted(f for f in args.src.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTS)
        if not files:
            p.error(f"no images found in {args.src}")
        outputs = [args.dst / (photo.stem + ".jpg") for photo in files]
    else:
        files, outputs = [args.src], [args.dst]

    input_paths = {photo.resolve() for photo in files}
    output_paths = {out.resolve() for out in outputs}
    if input_paths & output_paths:
        p.error("choose output paths separate from the source photos")
    if len(output_paths) != len(outputs):
        p.error("Two inputs share a name and would overwrite one output JPG: "
                + ", ".join(sorted({o.name for o in outputs if outputs.count(o) > 1})) + ". Rename them first.")

    names = {f.name for f in files} | {f.stem for f in files}
    unmatched = [k for k in settings if k not in names]
    if batch and unmatched:
        print(f"WARNING: CSV rows with no matching photo: {', '.join(unmatched)}")

    if batch and args.keep_box:
        p.error("use per-photo keep_box entries in the CSV for a batch")

    for idx, (photo, out) in enumerate(zip(files, outputs), 1):
        row = settings.get(photo.name, settings.get(photo.stem, {}) if batch else {})
        title = row.get("badge_title", args.badge_title)
        subtitle = row.get("badge_sub", args.badge_sub)
        try:
            aspect = _aspect_ratio(row.get("aspect") or args.aspect)
            keep_box = _keep_box(row.get("keep_box") or args.keep_box)
            with Image.open(photo) as im:
                framed = frame_image(
                    im,
                    brand_title=args.brand_title,
                    brand_sub=args.brand_sub,
                    badge_title=title,
                    badge_sub=subtitle,
                    show_ai_logo=not args.no_ai_logo,
                    show_hue_logo=not args.no_hue_logo,
                    max_dim=args.max_dim,
                    assets_dir=args.assets,
                    fonts_dir=args.fonts,
                    aspect=aspect,
                    keep_box=keep_box,
                )
        except ValueError as error:
            p.error(f"{photo.name}: {error}")
        _save_image(framed, out, args.quality)
        if batch:
            tag = f" [{title} / {subtitle}]" if title or subtitle else ""
            print(f"[{idx}/{len(files)}] {out.name} ({framed.width}x{framed.height}){tag}")
        else:
            print(f"Saved {out} ({framed.width}x{framed.height})")


if __name__ == "__main__":
    main()
