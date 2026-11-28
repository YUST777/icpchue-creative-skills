# ICPC HUE Blue Photo Frame — Pixel Specification

Every constant below was mathematically solved from raw↔framed photo pairs in the October 2026 Orientation Day photo set (achieved MAE `1.28–1.41 / 255` across both top and bottom gradients).

---

## 1. Color Tokens

| Element | Hex | RGBA |
|---|---|---|
| Gradient scrim (top & bottom) | `#0A3396` | `(10, 51, 150, α)` |
| Bottom-right badge title | `#F8C828` | `(248, 200, 40, 255)` |
| Primary wordmark & badge subtitle | `#FFFFFF` | `(255, 255, 255, 255)` |
| University subtitle (`Horus University – Egypt`) | `#E8F0FF` | `(232, 240, 255, 238)` |
| Vertical & horizontal hairline rules | `#FFFFFF` | `(255, 255, 255, 215)` |
| Soft drop shadow behind logos/text | `#041238` | `(4, 18, 56, 125)` |

---

## 2. Power-Law Gradient Scrims

Both top and bottom vignettes use the exact same Royal Deep Blue `#0A3396` with non-linear alpha falloff so faces and mid-frame subjects remain 100% untouched while corner logos stay legible over bright ceilings, projectors, or shirts:

- **Top Scrim:**
  - Height: `0.225 × H`
  - Max opacity at `y = 0`: `α = 192 / 255` (`75.3%`)
  - Curve: `α(y) = 192 × (1 - y / top_h)^1.65`
- **Bottom Scrim:**
  - Height: `0.340 × H`
  - Max opacity at `y = H - 1`: `α = 234 / 255` (`91.8%`)
  - Curve: `α(y) = 234 × ((y - y_start) / bot_h)^1.60`

---

## 3. Adaptive Geometry (`u`)

To keep proportions identical across **Landscape (`3:2`, `16:9`)**, **Portrait (`9:16`, `2:3`, `4:5`)**, and **Square (`1:1`)** photos, every logo, margin, divider, and font size scales from a single adaptive unit:

```text
u = min(0.065 * H, 0.058 * W)
if H > 1.15 * W: u *= 1.4   # portrait photos (e.g. 1080x1920): logos 1.4x bigger, approved Nov 2026
```

| Dimension | Formula | Landscape (`1400×933`) | Portrait (`787×1400`) |
|---|---|---|---|
| Base unit `u` | `min(0.065H, 0.058W)` | `60.6 px` | `45.6 px` |
| Horizontal margin `pad_x` | `0.69 × u` | `42 px` | `31 px` |
| Vertical margin `pad_y` | `0.64 × u` | `39 px` | `29 px` |
| Top-left Faculty of AI height | `1.03 × u` | `62 px` | `47 px` |
| Top-right HUE white height | `0.92 × u` | `56 px` | `42 px` |
| Bottom-left ICPC HUE badge height | `0.92 × u` | `56 px` | `42 px` |
| Bottom-left vertical divider height | `0.94 × u` | `57 px` | `43 px` |
| `ICPC HUE` font (`Montserrat-Bold`) | `0.44 × u` | `27 pt` | `20 pt` |
| `Horus University – Egypt` (`Montserrat-Medium`) | `0.245 × u` | `15 pt` | `11 pt` |
| Badge Title (`Montserrat-ExtraBold`, `#F8C828`) | `0.44 × u` | `27 pt` | `20 pt` |
| Badge Subtitle (`Montserrat-SemiBold`, `#FFFFFF`) | `0.285 × u` | `17 pt` | `13 pt` |

---

## 4. Export Quality Rules

- Always apply `ImageOps.exif_transpose()` before computing `W, H` so iPhone/Android vertical photos never rotate sideways.
- Save JPEGs with `quality=94, subsampling=0, optimize=True` (`4:4:4` chroma subsampling prevents red/yellow color bleeding around the Signal Yellow badge text and Eye of Horus red wing).
- Never use variable-font axis tweaks in Pillow for production batches; use the bundled static `Montserrat-{Medium,SemiBold,Bold,ExtraBold}.ttf` files for identical kerning on Linux, macOS, and Windows.
