#!/usr/bin/env python3
"""Build a HyperFrames project for an ICPC HUE vertical event reel (1080x1920, 30 fps).

  python gen_reel.py reel.json PROJECT_DIR --check   # writes PROJECT_DIR/crops.jpg: how every photo is framed
  python gen_reel.py reel.json PROJECT_DIR           # writes PROJECT_DIR/index.html + assets, ready to render

reel.json format: see references/example-reel.json. Photo paths are relative to reel.json.
"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
W, H, FPS = 1080, 1920, 30
PUSH = 0.4             # photo-to-photo push transition, seconds
INTRO_PHOTO = 1.0      # first photo before the title card
TITLE = 2.0            # title card
STAT = 1.6             # stat card ("TOP 5")
OUTRO = 4.0            # logo + follow us card
MAX_EDGE = 2400        # photos are resized to this long edge to keep renders fast
EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def yellow_numbers(text: str) -> str:
    """'TOP 5' -> 'TOP <span class=y>5</span>': every word with a digit turns yellow."""
    return " ".join(f'<span class="y">{esc(w)}</span>' if any(c.isdigit() for c in w) else esc(w) for w in text.split())


def load(spec_path: Path) -> dict:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base = spec_path.parent
    errors = []
    spec.setdefault("place_date", "")
    for key in ("title", "intro_photo", "sections"):
        if key not in spec:
            errors.append(f'missing "{key}"')
    photos = []

    def photo(p):
        p = {"file": p} if isinstance(p, str) else dict(p)
        f = base / p["file"]
        if not f.is_file():
            errors.append(f"photo not found: {p['file']}")
        elif f.suffix.lower() not in EXTS:
            errors.append(f"unsupported photo type (use jpg/png/webp): {p['file']}")
        p["path"] = f
        p.setdefault("fit", False)
        p.setdefault("focus", 0.5)
        photos.append(p)
        return p

    if "intro_photo" in spec:
        spec["intro_photo"] = photo(spec["intro_photo"])
    for i, s in enumerate(spec.get("sections", [])):
        if "stat" in s:
            s.setdefault("sub", "")
        elif "label" in s and s.get("photos"):
            if len(s["label"]) > 24:
                errors.append(f'section {i + 1}: label longer than 24 characters: "{s["label"]}"')
            for ph in s["photos"]:
                sub = ph.get("sub", "") if isinstance(ph, dict) else ""
                if len(sub) > 40:
                    errors.append(f'section {i + 1}: photo sub longer than 40 characters: "{sub}"')
            if len(s.get("sub", "")) > 40:
                errors.append(f'section {i + 1}: sub longer than 40 characters')
            s["photos"] = [photo(p) for p in s["photos"]]
            s.setdefault("sub", "")
        else:
            errors.append(f"section {i + 1}: needs either \"stat\" or \"label\" + \"photos\"")
    spec.setdefault("tagline", ["Building problem solvers.", "Inspiring the next generation."])
    spec.setdefault("website", "icpchue.com")
    spec.setdefault("photo_seconds", 1.5)
    if errors:
        raise SystemExit("reel.json problems:\n  " + "\n  ".join(errors))
    spec["_photos"] = photos
    return spec


def framed(p: dict) -> Image.Image:
    """The 1080x1920 picture the reel shows for photo p (cover crop at focus, or fit on a blurred copy)."""
    from PIL import ImageFilter
    im = ImageOps.exif_transpose(Image.open(p["path"])).convert("RGB")
    if p["fit"]:
        bg = ImageOps.fit(im, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(12)).resize((W, H))
        fg = ImageOps.contain(im, (W, H))
        bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
        return bg
    return ImageOps.fit(im, (W, H), centering=(float(p["focus"]), 0.5))


def check(spec: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    ph = spec["_photos"]
    tw, th, cols = 216, 384, 8
    rows = (len(ph) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (9, 18, 47))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(ph):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        sheet.paste(framed(p).resize((tw, th)), (x, y))
        d.text((x + 4, y + th + 4), f"{i + 1:02d} {Path(p['file']).name}"[:30], fill=(248, 200, 40))
    sheet.save(out / "crops.jpg", quality=88)
    print(f"wrote {out / 'crops.jpg'} ({len(ph)} photos)")


def build(spec: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for f in ("package.json", "hyperframes.json", "meta.json"):
        shutil.copy(HERE / f, out / f)
    if (out / "assets").exists():
        shutil.rmtree(out / "assets")
    shutil.copytree(ASSETS, out / "assets")
    pdir = out / "assets" / "photos"
    pdir.mkdir()
    for i, p in enumerate(spec["_photos"]):
        im = ImageOps.exif_transpose(Image.open(p["path"])).convert("RGB")
        im.thumbnail((MAX_EDGE, MAX_EDGE))
        p["src"] = f"assets/photos/{i:03d}.jpg"
        im.save(out / p["src"], quality=90)
        p["ratio"] = im.width / im.height

    ps = float(spec["photo_seconds"])
    clips, js, t = [], [], 0.0

    def img(p, kb_id):
        if p["fit"]:
            return (f'<img class="bgblur" src="{p["src"]}"/>'
                    f'<img id="{kb_id}" class="photo fit" src="{p["src"]}"/>')
        return f'<img id="{kb_id}" class="photo" src="{p["src"]}" style="object-position:{float(p["focus"]) * 100:.0f}% 50%"/>'

    logos = ('<img class="lg-l" src="assets/logo-icpc-hue.png"/>'
             '<div class="lg-r"><img class="ai" src="assets/logo-ai-faculty.png"/><i></i><img class="hue" src="assets/logo-hue-white.png"/></div>')
    chrome = '<div class="scrim top"></div><div class="scrim bot"></div>' + logos

    def add(html_, dur, enter_push=True):
        nonlocal t
        cid = f"c{len(clips)}"
        start = max(0.0, t - (PUSH if enter_push and clips else 0))
        clips.append(f'<div id="{cid}" class="scene clip" data-start="{start:.3f}" data-duration="{t + dur - start:.3f}" data-track-index="{len(clips)}">{html_}</div>')
        if enter_push and len(clips) > 1:
            prev = f"c{len(clips) - 2}"
            js.append(f'tl.fromTo("#{cid}",{{x:{W}}},{{x:0,duration:{PUSH},ease:"power3.inOut"}},{start:.3f});'
                      f'tl.to("#{prev}",{{x:-{W * 0.35:.0f},duration:{PUSH},ease:"power3.inOut"}},{start:.3f});')
        t += dur
        return cid, start

    # 1. intro photo, then title card over the same photo
    p0 = spec["intro_photo"]
    cid, s0 = add(img(p0, "kb0") + chrome, INTRO_PHOTO, enter_push=False)
    js.append(f'tl.fromTo("#kb0",{{scale:1}},{{scale:1.06,duration:{INTRO_PHOTO + TITLE:.2f},ease:"none"}},0);')
    cid, s1 = add(f'{img(p0, "kb0t")}<div class="tint"></div>'
                  f'<div class="title-card"><img class="big-logo" src="assets/logo-icpc-hue.png"/>'
                  f'<div class="brand">ICPC HUE</div><div class="ttl">{esc(spec["title"])}</div>' +
                  (f'<div class="pd">{esc(spec["place_date"])}</div>' if spec["place_date"] else '') + '</div>', TITLE, enter_push=False)
    js.append(f'tl.fromTo("#{cid} .tint",{{opacity:0}},{{opacity:1,duration:.35}},{s1:.3f});'
              f'tl.fromTo("#kb0t",{{scale:1.06}},{{scale:1.1,duration:{TITLE},ease:"none"}},{s1:.3f});'
              f'tl.from("#{cid} .big-logo",{{scale:.6,opacity:0,duration:.6,ease:"back.out(1.7)"}},{s1 + .1:.3f});'
              f'tl.from("#{cid} .brand",{{y:40,opacity:0,duration:.5,ease:"power3.out"}},{s1 + .3:.3f});'
              f'tl.from("#{cid} .ttl",{{y:40,opacity:0,duration:.5,ease:"power3.out"}},{s1 + .45:.3f});'
              f'tl.from("#{cid} .pd",{{opacity:0,duration:.5}},{s1 + .65:.3f});')

    # 2. sections
    n = 0
    for s in spec["sections"]:
        if "stat" in s:
            cid, st = add(f'<div class="stat-bg"></div>{logos}'
                          f'<div class="stat"><div class="num">{yellow_numbers(s["stat"])}</div><div class="ssub">{esc(s["sub"])}</div></div>', STAT)
            js.append(f'tl.from("#{cid} .num",{{scale:.7,opacity:0,duration:.5,ease:"back.out(1.6)"}},{st + PUSH * .6:.3f});'
                      f'tl.from("#{cid} .ssub",{{y:20,opacity:0,duration:.4,ease:"power2.out"}},{st + PUSH * .6 + .2:.3f});')
            continue
        for k, p in enumerate(s["photos"]):
            n += 1
            sub = p.get("sub", s["sub"])
            label = (f'<div class="label"><b></b><div class="lt">{esc(s["label"])}</div>'
                     f'<div class="ls">{esc(sub)}</div></div>')
            cid, st = add(img(p, f"kb{n}") + chrome + label, ps)
            js.append(f'tl.fromTo("#kb{n}",{{scale:1.0}},{{scale:1.07,duration:{ps + PUSH:.2f},ease:"none"}},{st:.3f});')
            if k == 0:
                js.append(f'tl.from("#{cid} .label b",{{scaleY:0,duration:.35,ease:"power2.out"}},{st + PUSH:.3f});'
                          f'tl.from("#{cid} .lt",{{x:-40,opacity:0,duration:.45,ease:"power3.out"}},{st + PUSH:.3f});'
                          f'tl.from("#{cid} .ls",{{opacity:0,duration:.4}},{st + PUSH + .2:.3f});')

    # 3. outro
    icons = "".join(f'<img src="assets/icons/brand-{i}.svg"/>' for i in ("facebook", "instagram", "linkedin", "tiktok"))
    tag = spec["tagline"]
    cid, st = add(f'<div class="outro-bg"></div>{logos}'
                  f'<div class="outro"><img class="big-logo" src="assets/logo-icpc-hue.png"/><div class="brand">ICPC HUE</div>'
                  f'<div class="tag">{esc(tag[0])}<br><span class="y">{esc(tag[1] if len(tag) > 1 else "")}</span></div>'
                  f'<i class="rule"></i><div class="follow">FOLLOW US</div><div class="icons">{icons}</div>'
                  f'<div class="pill">{esc(spec["website"])}</div></div>', OUTRO)
    js.append(f'tl.from("#{cid} .big-logo",{{scale:.5,opacity:0,duration:.6,ease:"back.out(1.7)"}},{st + .3:.3f});'
              f'tl.from("#{cid} .brand",{{y:40,opacity:0,duration:.5,ease:"power3.out"}},{st + .5:.3f});'
              f'tl.from("#{cid} .tag",{{y:30,opacity:0,duration:.5,ease:"power3.out"}},{st + .7:.3f});'
              f'tl.from("#{cid} .rule",{{scaleX:0,duration:.4}},{st + .9:.3f});'
              f'tl.from("#{cid} .follow, #{cid} .icons img, #{cid} .pill",{{y:20,opacity:0,duration:.4,stagger:.08}},{st + 1.0:.3f});')
    total = t

    css = """
@font-face{font-family:'M';src:url('assets/fonts/Montserrat-ExtraBold.ttf');font-weight:800}
@font-face{font-family:'M';src:url('assets/fonts/Montserrat-Bold.ttf');font-weight:700}
@font-face{font-family:'M';src:url('assets/fonts/Montserrat-SemiBold.ttf');font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0A3396;font-family:'M',sans-serif;color:#fff}
.scene{position:absolute;inset:0;overflow:hidden;background:#0A1E5C}
.photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:50% 50%}
.photo.fit{object-fit:contain}
.bgblur{position:absolute;inset:-60px;width:calc(100% + 120px);height:calc(100% + 120px);object-fit:cover;filter:blur(40px) brightness(.7)}
.scrim{position:absolute;left:0;right:0}
.scrim.top{top:0;height:22.5%;background:linear-gradient(to bottom,rgba(10,51,150,.75),rgba(10,51,150,0))}
.scrim.bot{bottom:0;height:40%;background:linear-gradient(to top,rgba(10,51,150,.92),rgba(10,51,150,0))}
.lg-l{position:absolute;left:44px;top:40px;height:64px}
.lg-r{position:absolute;right:44px;top:38px;display:flex;align-items:center;gap:14px}
.lg-r .ai{height:62px}.lg-r i{width:2px;height:50px;background:rgba(255,255,255,.85)}.lg-r .hue{height:52px}
.label{position:absolute;left:52px;bottom:250px;padding-left:22px}
.label b{position:absolute;left:0;top:4px;bottom:4px;width:6px;background:#F8C828;transform-origin:50% 100%}
.lt{font-weight:800;font-size:50px;letter-spacing:.01em;color:#F8C828;text-transform:uppercase;line-height:1.1}
.ls{font-weight:600;font-size:28px;margin-top:8px;color:#fff}
.tint{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,51,150,.78),rgba(10,51,150,.9))}
.title-card,.outro,.stat{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.big-logo{height:230px;margin-bottom:26px}
.brand{font-weight:800;font-size:116px;letter-spacing:-.01em;line-height:1}
.ttl{font-weight:800;font-size:60px;color:#F8C828;margin-top:18px;letter-spacing:.04em;text-transform:uppercase}
.pd{font-weight:600;font-size:30px;margin-top:22px}
.stat-bg,.outro-bg{position:absolute;inset:0;background:radial-gradient(900px 1200px at 50% 45%,#1F55D0 0%,#0A3396 55%,#071F66 100%)}
.num{font-weight:800;font-size:190px;letter-spacing:-.02em;line-height:1}
.y{color:#F8C828}
.ssub{font-weight:700;font-size:34px;letter-spacing:.16em;margin-top:24px;text-transform:uppercase}
.tag{font-weight:700;font-size:40px;line-height:1.35;margin-top:30px}
.rule{display:block;width:120px;height:3px;background:rgba(255,255,255,.7);margin:56px 0 36px}
.follow{font-weight:700;font-size:26px;letter-spacing:.3em}
.icons{display:flex;gap:44px;margin-top:30px}.icons img{width:58px;height:58px}
.pill{margin-top:44px;font-weight:700;font-size:30px;padding:12px 40px;border-radius:40px;background:rgba(255,255,255,.12);border:2px solid rgba(255,255,255,.3)}
"""
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{W}" data-height="{H}">
{''.join(clips)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{''.join(js)}
window.__timelines["main"] = tl;
</script></body></html>
"""
    (out / "index.html").write_text(doc, encoding="utf-8")
    print(f"wrote {out / 'index.html'}: {len(spec['_photos'])} photos, {total:.1f} s")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        raise SystemExit(__doc__)
    spec = load(Path(args[0]).resolve())
    out = Path(args[1]).resolve()
    check(spec, out) if "--check" in sys.argv else build(spec, out)
