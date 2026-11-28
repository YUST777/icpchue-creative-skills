---
name: icpc-session-deck
description: >-
  Build animated ICPC HUE PowerPoint (.pptx) training session decks in the
  official Navy, Royal Blue, and Signal Yellow visual style using pptxgenjs
  and OOXML click-by-click animations. Use when the user asks to create slides,
  a PowerPoint deck, session presentation, or visual algorithm walkthrough from
  instructor notes, whiteboard sketches, or Codeforces/HackerRank problems.
---

# ICPC HUE Session Deck Builder

Turn raw instructor notes, whiteboard photos, and C++ problem statements into a polished, animated 16:9 PowerPoint deck (`.pptx`) matching the ICPC HUE Season 2026/2027 Navy & Signal Yellow look.

> **Visual Target:** Inspect [references/visual-examples.png](./references/visual-examples.png) before designing slides. Every deck must match that spacing, typography, light/dark rhythm, and contrast.

## Workflow Graph

```mermaid
flowchart LR
    A[Instructor Notes<br/>Whiteboard · CF Problems] --> B[Plan Sections &amp;<br/>LIGHT / DARK Rhythm]
    B --> C[Write session-XX.js<br/>using scripts/lib.js]
    C --> D[Tag Step Reveals<br/>s.step = 1..N via anim.js]
    D --> E[Run node session-XX.js<br/>Build .pptx + OOXML timing]
    E --> F[Run render_preview.sh<br/>LibreOffice PNG Contact Sheet]
    F -->|Fix overlap / density| C
    F -->|Zero defects| G[Deliver Final .pptx]
```

## Setup (Once per Machine)

```bash
cd skills/icpc-session-deck/scripts
npm install
```

Requires Node.js 18+ (`pptxgenjs` + `jszip`). Optional for visual QA: `libreoffice` + `pdftoppm` + Python `Pillow`.

## Step-by-Step Procedure

1. **Read the Design System & Reference Decks.**
   - Read [references/design-system.md](./references/design-system.md) for exact colors, `13.333 × 7.5 in` coordinate grid, and every component API in [`scripts/lib.js`](./scripts/lib.js).
   - Pick the closest production reference:
     - Concept-heavy / live demo deck → [references/example-session-04.js](./references/example-session-04.js)
     - Interactive game + animated algorithm diagrams + CF problem walkthrough → [references/example-session-05.js](./references/example-session-05.js)

2. **Stay Faithful to the Instructor's Content.**
   - Only put on slides what the instructor actually plans to teach (notes, whiteboard examples, problem statements, live code). Do not invent filler slides or walls of prose.
   - Keep **one idea per slide**. Alternate `LIGHT` (`#F6F8FC`) and `DARK` (`#09122F`) masters to maintain energy and clear visual pacing.

3. **Create the Session Script (`session-XX-<topic>.js`).**
   - Initialize with `const D = require("./lib")({ title, sections })` and `const { anim, addAnimations } = require("./anim")`.
   - Start with `D.cover({ session, level, lines, sub, foot })` (uses [`assets/cover_bg.jpg`](./assets/cover_bg.jpg) + ICPC HUE, Faculty of AI, and HUE white logos).
   - Separate major topics with `D.divider(section, "01", "Topic", "One-line subtitle")`.
   - Use built-in helpers from `lib.js`:
     - `frame("LIGHT" | "DARK", section, kicker, title, sub)` — slide header + logo + rule + page number
     - `code(s, x, y, w, h, src, opts)` — syntax card (`//` comments auto-grey; prefix a line with `!` to highlight in Signal Yellow `#F7C531`)
     - `rows(s, x, y, w, items, dark, gap)` — numbered explanation points (badge #1 yellow)
     - `cells(s, x, y, vals, labels, opts)` — array / string / memory cell diagrams (`hi: [indices]` highlights cells in yellow)
     - `compare(s, left, right)` — side-by-side white cards (e.g., Bad vs Good, Without vs With)
     - `table(s, x, y, colW, head, body, opts)` — clean navy-header reference tables
   - For "Find the Output" challenges, put the answer in trainer speaker notes (`s.addNotes("Answer: ...")`), never on the visible slide.
   - End every deck with `D.closing()` (uses [`assets/closing.jpg`](./assets/closing.jpg)).

4. **Add Click-by-Click Animations (`anim.js`).**
   - Wrap any step-by-step slide with `const s = anim(frame(...))`.
   - Elements added while `s.step = 0` are visible immediately; set `s.step = 1`, `s.step = 2`, ... before adding shapes/text that should fade in together on click `N`.
   - Always finish the script with:
     ```js
     D.save(OUT).then(() => addAnimations(OUT)).then(() => console.log("animations added"));
     ```
   - `addAnimations()` injects native PowerPoint `<p:timing>` fade effects AND strips ZIP folder entries (which otherwise break Google Slides / cloud viewers).

5. **Build & Visually Audit Every Slide (Mandatory).**
   ```bash
   node session-XX-topic.js out/ICPC-HUE-Session-XX-Topic.pptx
   ./render_preview.sh out/ICPC-HUE-Session-XX-Topic.pptx /tmp/deck_preview
   ```
   - Open `/tmp/deck_preview/contact_sheet.png` and inspect EVERY slide for:
     - Text overflow or clipped code lines
     - Overlapping cells, labels, or arrows
     - Readable font sizes (body >= `14pt`, code >= `12–15pt`, titles `36pt`)
     - Clean RTL Arabic rendering (`rtlMode: true, lang: "ar-EG"`) when Arabic titles are used

## Non-Negotiable Rules

- **Fonts:** Always use `Noto Sans` for headings/body and `Courier New` for code (`Consolas` breaks width calculations on Linux/LibreOffice and web viewers).
- **Margins:** Keep all content inside `x ∈ [0.6, 12.73]` and `y ∈ [2.2, 7.0]` on `LIGHT`/`DARK` slides (header occupies `y = 0.3..2.1`).
- **No Raw Paste:** Never screenshot code from an IDE — always render real selectable text via `code(...)` so viewers can read and copy it cleanly.
