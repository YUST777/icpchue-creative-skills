---
name: icpc-certificate
description: Generate official print-ready ICPC HUE "Certificate of Appreciation" vector PDFs (A4 landscape) and 600 DPI PNGs for one person or a whole CSV roster, with bundled fonts and Horus University / Faculty of AI / ICPC HUE logos. Use for any ICPC HUE certificate, contestant/coach/supervisor appreciation award, or ECPC/event certificate batch.
---

# ICPC HUE Certificate of Appreciation

Follow these steps in order.

## Before you start

- `SKILL` = the absolute path of the folder that holds this `SKILL.md`. Start every shell command with `SKILL=/that/absolute/path` (set it again in each new shell).
- Windows: every command runs inside WSL (Ubuntu), set up once by `icpc-setup`. Agent shell already in Ubuntu (`uname -r` contains `microsoft`) → run commands as written. Agent shell is PowerShell, cmd or Git Bash → write each command block to a file and run it with `wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh"` (Git Bash: prefix `MSYS_NO_PATHCONV=1`). Paths must be the Ubuntu form: `C:\Users\me\roster.csv` = `/mnt/c/Users/me/roster.csv`. Details: [WINDOWS.md](../../docs/WINDOWS.md). macOS and Linux: a normal terminal.
- Run commands with `bash` (not `sh`).
- Python: always run `~/.icpc-venv/bin/python` (made in Step 1). Never `pip install` into the system Python.

## Golden rules

1. **Exact spelling only.** Every recipient name, role/team, date, and signer name comes strictly from the user's message or CSV. Never guess spelling, never invent a team name or role.
2. **Never store real rosters inside `$SKILL`.** Keep the user's CSV and generated output in the user's working folder, never inside the skill directory.
3. **Clean up old spellings.** When regenerating a certificate to fix a name spelling, delete the old file in `<out>/pdf/` and `<out>/png/` first so the old spelling is not left behind.
4. **Always inspect rendered PNGs.** Open at least the longest name and one sample per role preset before handing over.

## Step 1. Setup (once per machine)

```bash
python3 -m venv ~/.icpc-venv            # skip if ~/.icpc-venv already exists
~/.icpc-venv/bin/pip install -q -r "$SKILL/scripts/requirements.txt"
pdftoppm -v 2>&1 | head -1              # from poppler-utils / poppler
which google-chrome google-chrome-stable chromium chromium-browser || echo "set CHROME=/path/to/chrome"
```

Missing?
- `pdftoppm`: Linux/WSL `sudo apt install poppler-utils`; macOS `brew install poppler`.
- Chrome/Chromium: install Google Chrome or Chromium, or pass `--chrome /path/to/chrome` (or set `CHROME=...`).

Fonts (Graduate, Kaushan Script, Montserrat — all SIL OFL) and logos (`logo-icpc-hue.png`, `logo-ai-faculty.png`, `logo-hue.png`) are bundled in `$SKILL/assets/`, so no internet is needed.

## Step 2. Collect inputs

| Input | Default if not given |
|---|---|
| Recipient(s) | required: ask (one name, a list in chat, or a `roster.csv`) |
| Date (`--date`) | ask if not mentioned (script default: `17 October 2026`) |
| Role line under name (`role`) | empty (hidden), e.g. `Contestant · Team Horus` |
| Paragraph preset (`text`) | `contestant`, `coach`, `supervisor`, or `general` |
| Signer (`--signer-name`, `--signer-title`) | `Prof. Dr. Hossam El-Din Mostafa` / `Dean, Faculty of Artificial Intelligence` |
| Output folder `OUT` | `<roster folder>/certificates_out` (or next to the user's files) |

Names given in chat instead of a CSV? Write `roster.csv` in the user's folder (not inside `$SKILL`):

```csv
name,role,text
Youssef Ahmed,Contestant · Team Horus,contestant
Omar Khaled,Coach,coach
Dr. Salma Mahmoud,Faculty Supervisor,supervisor
Nour El-Din Tarek,Organizing Committee,general
```

Example: [roster-example.csv](./references/roster-example.csv). Long names shrink automatically in Kaushan Script so they stay inside the name line.

## Step 3. Run

Pick the command that matches:

```bash
# one certificate (PDF + 600 DPI PNG)
~/.icpc-venv/bin/python "$SKILL/scripts/clean.py" \
  "Youssef Ahmed" "$OUT/Youssef Ahmed.pdf" \
  --date "17 October 2026" \
  --role "Contestant · Team Horus" \
  --text contestant \
  --png "$OUT/Youssef Ahmed.png"

# whole roster -> $OUT/pdf/, $OUT/png/, and $OUT/all-certificates.pdf
~/.icpc-venv/bin/python "$SKILL/scripts/make_all.py" \
  roster.csv "$OUT" \
  --date "17 October 2026"

# regenerate only specific 1-based rows (fast, for name fixes; refreshes all-certificates.pdf too)
~/.icpc-venv/bin/python "$SKILL/scripts/make_all.py" \
  roster.csv "$OUT" \
  --date "17 October 2026" \
  --only 7 23
```

Useful options on both scripts:
- `--signer-name "..."` and `--signer-title "..."` — change the signature block (leaves space above the line for a real signature).
- `--title-font Graduate` — default bundled varsity font; other options (`Alfa Slab One`, `Bevan`, `Ultra`, `Holtwood One SC`) require internet to load from Google Fonts.
- `--dpi 300` or `--no-png` — faster drafts; use the default `600` DPI for print/sharing.

Need custom paragraph wording that does not match `contestant`, `coach`, `supervisor`, or `general`? Copy `clean.py` to the user's working folder (never edit `$SKILL` for a one-off event) or ask the user to confirm the exact 4 lines before generating.

## Step 4. Check

1. Count: `ls "$OUT/pdf" | wc -l` and `ls "$OUT/png" | wc -l` must equal the number of non-empty rows in `roster.csv`, and `$OUT/all-certificates.pdf` must have the same page count.
2. Open rendered PNGs — if 10 or fewer, open all; if larger, open the **longest name**, the **shortest name**, and one per `text` preset (`contestant`, `coach`, `supervisor`, `general`). Confirm:
   - [ ] Title (`CERTIFICATE` / `OF APPRECIATION`) rendered in Graduate + Montserrat (not fallback Arial/Times).
   - [ ] Recipient name rendered in Kaushan Script, centered inside the name line, not touching the side ticks.
   - [ ] All three logos (ICPC HUE top-left; Faculty of AI | Horus University top-right) crisp and aligned.
   - [ ] Date, role line, paragraph wording, and signer name/title match the user's brief with zero typos.
   - [ ] Blue torn-paper corner and bottom-left yellow/blue stripes intact with clean margins.

Look target: [visual-examples.png](./references/visual-examples.png).

## Step 5. Hand over

Send the output folder (or single PDF/PNG). Message, three short lines:
1. `N certificates generated (A4 vector PDF + 600 DPI PNG) + combined all-certificates.pdf.`
2. Date, signer, and preset counts (`X contestant, Y coach, ...`).
3. Any long names that auto-shrunk or skipped empty CSV rows, or "none".
