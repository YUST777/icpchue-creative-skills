# ICPC HUE Lesson Video — Blue Motion Graphics Design System

## Visual Direction
Clean, technical, high-contrast coding-community aesthetic: a deep midnight-navy canvas with one saturated brand blue for transitions and a crisp sky-blue highlight for Arabic subtitles and progress bars. Fast, decisive motion — solid blue wipe panels sweep between chapters while titles rise smoothly into place.

---

## Color Tokens

| Role | Hex | Usage |
|---|---|---|
| Ground (Deep Navy) | `#06152B` | Full canvas background + lower-third glass fill (`rgba(6,21,43,0.92)`) |
| Surface (Navy) | `#0B2A55` | Radial top-right atmospheric glow (`#0E3470` peak) |
| Brand Blue | `#1F65A4` | Transition wipe panels, lower-third number badge, video fade-in/out color (`0x1F65A4`) |
| Sky Blue | `#5AB0FF` | Eyebrows, Arabic titles, chapter numbers, progress fill, dot grid (`16%` alpha) |
| Ink | `#F4F8FF` | Primary English headings and agenda items |
| Muted Ink | `#9DB6D6` | Topic keywords, chapter timestamps, progress track (`22%` alpha) |

> **Gold Rule:** The ICPC HUE Eye of Horus logo keeps its original gold. Never recolor the logo, and do not introduce yellow/gold/red/green accents elsewhere inside video cards.

---

## Typography

| Element | Font | Weight / Size | Notes |
|---|---|---|---|
| Overview & Part Titles | `Inter` | `800` · `96px` (overview) / `136px` (part) | Tight tracking (`-0.025em`), `line-height: 1.02` |
| Eyebrow / Kicker | `Inter` | `600` · `28px` | Uppercase, wide tracking (`+0.18em`), Sky Blue |
| Arabic Chapter Title | `Noto Kufi Arabic` | `700` · `84px` (card) / `32px` (lower) | Bundled local TTF, RTL, pure Arabic phrasing |
| Subtitle Keywords | `Inter` | `600` · `40px` | Muted Ink (`#9DB6D6`), single line |
| Agenda Rows | `Inter` | `600` · `34px` (`white-space: nowrap`) | 2-column grid, tabular timestamps right-aligned |
| Watermark Chapter Number | `Inter` | `800` · `760px` | Right edge, `rgba(90,176,255,0.09)` |

---

## Motion Choreography (30 fps)

| Asset | Duration | Timing & Easing |
|---|---|---|
| **Session Overview (`sc0`)** | `10.0s` | Blue panel wipes out `0.10–0.65s` (`power4.inOut`), logo/title enter `0.50–1.50s` (`expo.out`), agenda rows stagger `0.10s` from `1.10s`, blue exit wipe `9.45–9.95s` |
| **Part Title Card (`sc1..N`)** | `3.6s` | Blue panel wipes out `0.10–0.65s`, watermark/title/Arabic/sub rise `0.40–1.70s`, progress bars fill `0.90s+`, blue exit wipe `3.05–3.55s` |
| **Lower Third (`lt0..N-1`)** | `7.0s` | Transparent VP9 (`yuva420p`) at `left: 80px, bottom: 84px`; slides in from left at `0.40s` (`expo.out`, `0.6s`), exits left at `6.30s` (`power2.in`, `0.5s`) |
| **Lecture Edges** | `0.4s` in / `0.5s` out | Video fades from/to `#1F65A4` (`BLUE`) so card wipe → lecture feels seamless; subtle filtered pink-noise whoosh on card edges |

---

## What NOT to Do
- Never use pure `#000000` black backgrounds or harsh drop shadows.
- Never let text drop below `22px` (unreadable on mobile YouTube).
- Never place lower thirds near the center of the screen (blocks code/whiteboard).
- Never use `Math.random()` or unseeded loops inside HyperFrames (breaks deterministic multi-worker rendering).
- Never hardcode a session title inside `gen_overlays.py` — always read `plan.SESSION_EYEBROW` and `plan.SESSION_TITLE_LINES`.
