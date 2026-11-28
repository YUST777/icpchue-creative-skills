# ICPC HUE Session Deck — Design System & Component API

All measurements are in inches on `LAYOUT_WIDE` (**13.333 × 7.5 in**, 16:9).

## Running the bundled tools

Node.js 18+ runs the generator. From the skill directory, install dependencies and build the bundled Strings & Functions example.

```bash
npm --prefix scripts install
node references/example-session-04.js /path/to/session-04.pptx
bash scripts/render_preview.sh /path/to/session-04.pptx /path/to/new-preview
```

The preview helper uses LibreOffice, Poppler and Pillow. Use a new preview directory for each build. Open the individual PNGs for slides with dense code or small labels.

For a new deck, import `scripts/lib.js` and, for staged reveals, `scripts/anim.js` using paths relative to your generator. `D.cover()` and `D.closing()` use the packaged artwork. `D.save(outputPath)` writes the editable PowerPoint. The Ad-Hoc example uses original instructor and problem screenshots that must be supplied separately. Its source also works as a reference for diagram layout.

---

## 1. Color Palette (`D.C`)

| Token | Hex | Role |
|---|---|---|
| `NAVY` | `#09122F` | Dark slide background, table headers, callout cards |
| `INK` | `#0B1533` | Primary dark text on light slides, text inside yellow chips |
| `CARD` | `#0A1430` | Code card fill on `LIGHT` slides |
| `CARD2` | `#141F4A` | Elevated dark card / code fill on `DARK` slides |
| `YEL` | `#F7C531` | Signal Yellow — session chips, step #1 badge, `!` code highlights, active cells |
| `BLUE` | `#1D4ED8` | Wordmark on light slides, section labels, array indices, links |
| `LIGHT` | `#F6F8FC` | Light slide background (cool off-white, zero glare on projectors) |
| `WHITE` | `#FFFFFF` | Cards on light slides, primary text on dark slides |
| `LINE` | `#E3E7F0` | Subtle horizontal rules and table borders on light slides (`#1B2652` on dark) |
| `PALE` | `#EEF1F8` | Secondary numbered badge fill on light slides |
| `MUTED` | `#5B6B85` | Subtitles, kickers, and helper annotations on light slides |
| `SOFT` | `#AEB8D3` | Subtitles, kickers, and helper annotations on dark slides |
| `CODE` | `#E6EAF2` | Default monospace code color inside code cards |
| `COMMENT` | `#7C8BB0` | Auto-colored `//` comment text inside `code()` |
| `GREEN` | `#16A34A` | Correct approach / positive checks (`✓`) |
| `RED` | `#DC2626` | Common traps / errors (`✗`) |

---

## 2. Safe Layout Grid (`13.333 × 7.5 in`)

| Zone | Coordinates | Notes |
|---|---|---|
| Top header bar | `y = 0.30..0.72`, `x = 0.60..12.73` | Logo (`0.60`), wordmark (`1.32`), kicker (`2.90`), slide # (`12.30`) |
| Header rule | `y = 0.88`, `w = 12.13` | Full-width hairline divider |
| Slide title | `y = 1.12`, `h = 0.75` | `36pt Bold Noto Sans` |
| Slide subtitle | `y = 1.88`, `h = 0.40` | `16pt Noto Sans` (optional) |
| **Safe content box** | **`x = 0.60..12.73`, `y = 2.40..7.00`** | **12.13 in wide × 4.60 in tall** |
| Two-column split | Left `x = 0.60, w = 5.95` · Right `x = 6.80, w = 5.93` | `0.25 in` gutter |
| Wide code + notes | Left code `x = 0.60, w = 7.40` · Right notes `x = 8.40, w = 4.33` | `0.40 in` gutter |

---

## 3. Component Reference (`scripts/lib.js`)

### `D.cover({ session, level, lines, sub, foot, size })`
Full-bleed navy photo background (`assets/cover_bg.jpg`) with ICPC HUE top-left, Faculty of AI + HUE white top-right, yellow `SESSION XX · LEVEL Y` pill, stacked bold title (`size` defaults to `60`, use `50` for long titles), subtitle, and season footer.

### `D.divider(section, num, title, subtitle)`
Full-navy section break slide with oversized yellow section number (`00`, `01`, `02`), `40pt` white title, and `18pt` soft subtitle.

### `D.frame(master, section, kicker, title, sub)`
Creates a `LIGHT` or `DARK` slide using the registered master and populates the `kicker` (auto-uppercased), `title`, and optional `sub` placeholders.

### `D.code(s, x, y, w, h, src, { fill, size })`
Draws a rounded dark code card (`rectRadius: 0.12`).
- Any text starting at `//` automatically renders in `C.COMMENT` (`#7C8BB0`).
- Prefix any line with `!` (the `!` is stripped) to highlight that critical line in `C.YEL` (`#F7C531`).
- Use `fill: C.CARD2` on `DARK` slides so the code block lifts cleanly off the `#09122F` canvas.

### `D.rows(s, x, y, w, items, dark, gap)`
Renders stacked `[label, text]` items with circular numbered badges (`1` in Signal Yellow, `2..N` in `PALE`/`CARD2`) and hairline separators.

### `D.cells(s, x, y, vals, labels, { w, h, fs, hi, dark })`
Draws contiguous monospace boxes for arrays, strings, prefix sums, or difference arrays.
- `labels`: array of row arrays rendered below each box (row 0 = blue/yellow index, row 1 = muted annotation).
- `hi`: index or array of indices highlighted in Signal Yellow (`C.YEL`).

### `D.compare(s, [labL, colL, txtL, srcL], [labR, colR, txtR, srcR], { size })`
Two side-by-side white cards (`y = 2.6..6.9`) with colored uppercase headers, summary sentences, and embedded code blocks.

### `D.table(s, x, y, colW, head, body, { mono, rowH })`
Navy header table with bold blue column 0 and optional monospace columns (`mono: [0, 2]`).

### `D.closing()`
Full-bleed closing slide (`assets/closing.jpg`) with "Questions?" prompt, website, and social icons.

---

## 4. Click-by-Click Animation (`scripts/anim.js`)

```js
const { anim, addAnimations } = require("./anim");

const s = anim(frame("LIGHT", "Topic", "Step-by-step", "How Prefix Sum Works", ""));
// s.step is 0 here -> visible immediately when slide opens
cells(s, 2.0, 2.8, [2, 4, 1, 5, 3]);

s.step = 1; // Fades in on Click 1
code(s, 0.6, 5.2, 7.0, 1.5, "pre[i] = pre[i - 1] + a[i];");

s.step = 2; // Fades in on Click 2
cells(s, 2.0, 4.0, [0, 2, 6, 7, 12, 15], null, { hi: [3] });
```

When using `anim()`, save the deck first and then run `await addAnimations(OUT)` to write native PowerPoint click timings. Test the sequence in PowerPoint when available. Other viewers can differ in how they import or play the timings.
