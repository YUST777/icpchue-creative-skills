# Co-Worker Quick-Start Handbook

This handbook lets any teammate produce **identical, publication-grade ICPC HUE decks, framed event photos, and edited session videos** using their AI coding agent (Antigravity, Claude Code, Codex, or Cursor).

---

## 1. One-Time Setup (5 Minutes)

```bash
# 1. Clone the skills repository
git clone https://github.com/YUST777/icpchue-creative-skills.git
cd icpchue-creative-skills

# 2. Install all 3 skills into your AI agent
./install.sh --antigravity      # or --claude / --codex / --all

# 3. Install runtime dependencies
cd skills/icpc-session-deck/scripts && npm install && cd ../../..
pip install -r skills/icpc-photo-frame/scripts/requirements.txt
```

> **Alternative (1-line agent installer):**
> ```bash
> npx skills add YUST777/icpchue-creative-skills
> ```

---

## 2. Copy-Paste Prompts for Your AI Agent

### Skill 1 — Creating a Session PowerPoint Deck (`icpc-session-deck`)
> *"Use the `icpc-session-deck` skill to build Session 06 (Level 0): STL & Complexity from `notes/session06.md` and the problem screenshots in `notes/problems/`. Follow the exact Navy/Yellow design system, alternate LIGHT and DARK slides, add click-by-click `anim.js` step reveals for all array/stack/queue diagrams, put challenge answers in speaker notes, render the LibreOffice contact sheet preview, and visually verify every slide."*

**Quality Gate before sending to the instructor:**
- [ ] Cover slide has the correct Session number, Level, title, and all 3 logos.
- [ ] Every slide inspected in `preview/contact_sheet.png` — zero text clipping or overlap.
- [ ] Step-by-step slides have `s.step = 1..N` and `addAnimations()` ran cleanly.
- [ ] Code uses `Courier New` and `!` yellow highlights on key lines.

---

### Skill 2 — Framing Event Photos in Blue (`icpc-photo-frame`)
> *"Use the `icpc-photo-frame` skill to add the official ICPC HUE blue frame to all photos in `raw_photos/` and save them to `framed_photos/` at `--max-dim 1400`. Use `badges.csv` for the award badges (`1ST PLACE / Team ...`, `CERTIFICATES / ...`) and leave regular crowd shots clean without a bottom-right badge. Spot-check a landscape, portrait, and badged photo."*

**Quality Gate before posting on Facebook / Instagram / LinkedIn:**
- [ ] Both landscape and portrait photos are oriented upright (EXIF auto-transposed).
- [ ] Blue `#0A3396` top & bottom gradients look smooth with crisp corner logos.
- [ ] No face is obscured by top logos or bottom lockups.
- [ ] Award badge titles are uppercase Signal Yellow `#F8C828` with concise subtitles.

---

### Skill 3 — Editing a Full Session Recording (`icpc-lesson-video`)
> *"Use the `icpc-lesson-video` skill to fully edit `recordings/session06_raw.mp4` for Level 0 · Session #6: `<Topic Title>`. Check the Google Meet screen-share crop (`960:540:0:90` → `1920x1080`) so zero Meet sidebar or avatars appear, cut intro waiting, post-session chatter, and dead air > 7.5s, confirm the cut list with me first, render the blue HyperFrames cards & Arabic/English lower thirds, master the audio via `audio.sh`, assemble the 1080p MP4 + `H:MM:SS` YouTube chapters, and run `verify_all.py`."*

**Quality Gate before uploading to YouTube:**
- [ ] Opening agenda card shows the **right session title** and all chapters on clean single lines.
- [ ] `verification/all_lowers.png` confirms **0% Meet UI / black bars** on every part.
- [ ] `verify_all.py` reports `A/V DRIFT: 0.000s`, consistent `-17..-20 dB` loudness (`-1.5 dB` peak), and `DECODE AUDIT: PASS (0 errors)`.
- [ ] `out/chapters.txt` starts at `00:00` and formats timestamps >= 1 hour as `H:MM:SS`.

---

## 3. Troubleshooting

| Issue | Fix |
|---|---|
| HyperFrames refuses to run on Linux (`~/.cache` permissions) | Run `chmod 700 ~/.cache` then retry `npx -y hyperframes render ...` |
| LibreOffice preview shows different code widths | Never change `MONO` away from `"Courier New"` in `lib.js` |
| Edited a title card in `icpc-lesson-video` and don't want to re-encode 2 hours of video | Delete ONLY `out/work/000_agenda.mp4` (or `out/work/*_card*.mp4`), then re-run `python3 assemble.py` — remuxes in ~30s! |
| Audacity cuts off a 2-hour MP4 around 37 min | Never feed raw Meet MP4s directly to Audacity; use `./audio.sh` (FFmpeg 2-pass linear `-16 LUFS`). |
