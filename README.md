# ICPC HUE Creative Skills

> **Three production-tested AI agent skills** — complete with reusable engines, brand assets, visual reference sheets, and automated QA scripts — so any teammate can produce **identical ICPC HUE PowerPoint decks, blue-framed event photos, and fully edited YouTube lesson videos**.

![ICPC HUE Creative Skills Architecture Graph](docs/architecture-graph.png)

---

## How the Three Skills Fit Together

```mermaid
flowchart TB
    subgraph BRAND["Shared ICPC HUE Brand Core (brand/)"]
        B1["Logos: ICPC HUE · Faculty of AI · HUE White"]
        B2["Palette: #09122F Navy · #0A3396 Royal · #1F65A4 Brand · #5AB0FF Sky · #F7C531 Yellow"]
        B3["Typography: Noto Sans · Montserrat · Inter · Noto Kufi Arabic"]
    end

    subgraph S1["Skill 1: icpc-session-deck"]
        direction TB
        S1A["Notes + Whiteboard + CF Problems"] --> S1B["lib.js Masters + anim.js OOXML"]
        S1B --> S1C["render_preview.sh Visual QA"]
        S1C --> S1D["Animated 16:9 .pptx Deck"]
    end

    subgraph S2["Skill 2: icpc-photo-frame"]
        direction TB
        S2A["Raw Event Photo / Album / CSV"] --> S2B["EXIF + #0A3396 Top/Bottom Scrims"]
        S2B --> S2C["Adaptive Unit u = min(0.065H, 0.058W)"]
        S2C --> S2D["Framed Social JPG/WebP + Badges"]
    end

    subgraph S3["Skill 3: icpc-lesson-video"]
        direction TB
        S3A["Raw Google Meet Recording"] --> S3B["960x540 Crop + Whisper + Silences"]
        S3B --> S3C["HyperFrames Cards/Lowers + audio.sh -16 LUFS"]
        S3C --> S3D["Chunked assemble.py + verify_all.py"]
        S3D --> S3E["1080p MP4 + H:MM:SS Chapters"]
    end

    BRAND --> S1
    BRAND --> S2
    BRAND --> S3
    S1D -. "Presented during live session" .-> S3A
```

---

## Quick Install

### Option A — One-Command Skills CLI
```bash
npx skills add YUST777/icpchue-creative-skills
```

### Option B — Clone & Run `install.sh`
```bash
git clone https://github.com/YUST777/icpchue-creative-skills.git
cd icpchue-creative-skills

./install.sh --antigravity   # Antigravity (~/.gemini/config/skills)
./install.sh --claude        # Claude Code (~/.claude/skills)
./install.sh --codex         # Codex (~/.codex/skills)
./install.sh --all           # Install into all three
```

> **Antigravity Workspace Auto-Discovery:** Opening this cloned repository directly in Antigravity automatically activates all 3 skills via [`.agents/skills.json`](.agents/skills.json).

---

## The Three Skills

### 1. [`icpc-session-deck`](skills/icpc-session-deck/SKILL.md) — AI PowerPoint Session Decks
Generates animated 16:9 widescreen `.pptx` decks in the ICPC HUE Navy & Signal Yellow look using `pptxgenjs` and custom OOXML `<p:timing>` step-by-step fade-in injections.

- **Key Capabilities:** `LIGHT`/`DARK` master rhythm, syntax-highlighted code cards (`!` lines highlight in Signal Yellow, `//` auto-grey), interactive array/prefix-sum/difference-array cell diagrams, RTL Arabic game slides, speaker-note answers, and LibreOffice PNG contact-sheet QA.
- **Skill Runbook:** [`skills/icpc-session-deck/SKILL.md`](skills/icpc-session-deck/SKILL.md)
- **References:** [`design-system.md`](skills/icpc-session-deck/references/design-system.md) · [`example-session-04.js`](skills/icpc-session-deck/references/example-session-04.js) · [`example-session-05.js`](skills/icpc-session-deck/references/example-session-05.js)
- **Engine:** [`lib.js`](skills/icpc-session-deck/scripts/lib.js) · [`anim.js`](skills/icpc-session-deck/scripts/anim.js) · [`render_preview.sh`](skills/icpc-session-deck/scripts/render_preview.sh)

![Session Deck Visual Examples](skills/icpc-session-deck/references/visual-examples.png)

---

### 2. [`icpc-photo-frame`](skills/icpc-photo-frame/SKILL.md) — Official Blue Event Photo Frames
Applies the exact Season 2026/2027 Royal Deep Blue (`#0A3396`) top & bottom gradient scrims, Faculty of AI emblem, HUE white mark, ICPC HUE Eye of Horus wordmark lockup, and optional Signal Yellow (`#F8C828`) award/category badges across single photos or whole albums.

- **Key Capabilities:** Pixel-accurate curve fit (`MAE < 1.5 / 255` vs master orientation photos), automatic EXIF orientation, adaptive scaling (`u = min(0.065H, 0.058W)`) for Landscape, Portrait, and Square shots, static bundled `Montserrat` fonts, and CSV-driven batch award badges.
- **Skill Runbook:** [`skills/icpc-photo-frame/SKILL.md`](skills/icpc-photo-frame/SKILL.md)
- **References:** [`frame-spec.md`](skills/icpc-photo-frame/references/frame-spec.md) · [`batch-example.csv`](skills/icpc-photo-frame/references/batch-example.csv)
- **CLI Tool:** [`frame_photo.py`](skills/icpc-photo-frame/scripts/frame_photo.py)

```bash
# Clean event photo
python3 skills/icpc-photo-frame/scripts/frame_photo.py raw.jpg framed.jpg

# Award photo with yellow badge
python3 skills/icpc-photo-frame/scripts/frame_photo.py raw.jpg framed.jpg \
  --badge-title "1ST PLACE" --badge-sub "Team 2MA"

# Batch entire album with per-photo CSV badges
python3 skills/icpc-photo-frame/scripts/frame_photo.py raw_dir/ framed_dir/ \
  --csv badges.csv --max-dim 1400
```

![Photo Frame Visual Examples](skills/icpc-photo-frame/references/visual-examples.png)

---

### 3. [`icpc-lesson-video`](skills/icpc-lesson-video/SKILL.md) — Full Session Video Editing Pipeline
Turns a raw 2–3 hour Google Meet session recording into a clean, chaptered 1080p YouTube master with zero Meet sidebar/avatars, dead-air cuts, bilingual blue HyperFrames motion graphics, broadcast-leveled audio, and automated QA verification.

- **Key Capabilities:** Pixel-exact Google Meet screen crop (`crop=960:540:0:90` → `1920×1080` Lanczos), dynamic overview & part title cards (`Noto Kufi Arabic` + `Inter`), transparent VP9 lower thirds, 2-pass linear EBU R128 speech mastering (`-16 LUFS`, `-1.5 dBTP`), parallel chunked `assemble.py`, YouTube `H:MM:SS` chapters, and `verify_all.py` (`0.000s` drift, 5-slice loudness, 0 decode errors, contact sheets).
- **Skill Runbook:** [`skills/icpc-lesson-video/SKILL.md`](skills/icpc-lesson-video/SKILL.md)
- **References:** [`design-system.md`](skills/icpc-lesson-video/references/design-system.md) · [`example-plan.py`](skills/icpc-lesson-video/references/example-plan.py) · [`example-chapters.txt`](skills/icpc-lesson-video/references/example-chapters.txt)
- **Pipeline Scripts:** [`plan.py`](skills/icpc-lesson-video/scripts/plan.py) · [`gen_overlays.py`](skills/icpc-lesson-video/scripts/gen_overlays.py) · [`assemble.py`](skills/icpc-lesson-video/scripts/assemble.py) · [`audio.sh`](skills/icpc-lesson-video/scripts/audio.sh) · [`verify_all.py`](skills/icpc-lesson-video/scripts/verify_all.py)

![Lesson Video Visual Examples](skills/icpc-lesson-video/references/visual-examples.png)

---

## Repository Structure

```text
icpchue-creative-skills/
├── .agents/skills.json                  # Auto-discovers ./skills in Antigravity
├── README.md                            # System overview, Mermaid graphs & visual previews
├── install.sh                           # One-command installer for AI agents
├── brand/
│   ├── ICPC-HUE-Brand-Guide.md          # Unified Season 2026/2027 visual standard
│   └── assets/                          # Master ICPC HUE, Faculty of AI & HUE logos
├── docs/
│   ├── architecture-graph.png           # High-res 1920x1080 visual explanation graph
│   └── COWORKER-GUIDE.md                # Copy-paste AI prompts, QA gates & troubleshooting
└── skills/
    ├── icpc-session-deck/               # Skill 1: PowerPoint decks (pptxgenjs + OOXML anim)
    ├── icpc-photo-frame/                # Skill 2: Royal Blue event photo frames (Pillow/NumPy)
    └── icpc-lesson-video/               # Skill 3: Full 1080p lesson video editing (FFmpeg + HyperFrames)
```

---

## Co-Worker Handbook & Brand Guide

- **New teammate?** Start with [`docs/COWORKER-GUIDE.md`](docs/COWORKER-GUIDE.md) for copy-paste AI prompts and QA checklists.
- **Need color hex codes, fonts, or logo rules?** See [`brand/ICPC-HUE-Brand-Guide.md`](brand/ICPC-HUE-Brand-Guide.md).
