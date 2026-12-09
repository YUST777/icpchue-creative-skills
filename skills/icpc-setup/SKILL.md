---
name: icpc-setup
description: One-time setup of a computer for all ICPC HUE creative skills - installs ffmpeg, Node 22, LibreOffice, Python packages, fonts, the Google Colab CLI, Audacity 3 and the Audacity MCP server, and registers the MCP in Claude Code and Antigravity. Use when the user says "set up my computer", "install everything", "setup the skills", or when another ICPC skill's Step 1 fails.
---

# ICPC HUE Setup

Follow these steps in order. Do the work yourself; only the items marked **user** need a human.

## Before you start

- `SKILL` = the absolute path of the folder that holds this `SKILL.md`. Start every shell command with `SKILL=/that/absolute/path`.
- Windows: everything runs inside WSL (Ubuntu). Check with `wsl -l -v` in PowerShell (or `uname -r` containing `microsoft` if your shell is already Ubuntu).
  - No WSL → tell the user exactly this, then stop until they say done: "Open PowerShell as administrator, run `wsl --install`, restart the computer, open Ubuntu from the Start menu and pick a user name and password, then in PowerShell run `wsl --update`."
  - Agent shell is PowerShell, cmd or Git Bash (not Ubuntu) → run Step 1 as `wsl -e bash -l "<Ubuntu path of $SKILL>/scripts/setup.sh"` (Git Bash: prefix `MSYS_NO_PATHCONV=1`), where the Ubuntu path is `wsl wslpath -a '<Windows path of the skill folder>'`. After setup, run every other command block through `icpc-run` as in [WINDOWS.md](../../docs/WINDOWS.md).
- Run commands with `bash` (not `sh`).
- Never type, ask for, or store the user's passwords (computer, Google, GitHub).

## Step 1. Run the setup script

```bash
bash "$SKILL/scripts/setup.sh" 2>&1 | tee ~/icpc-setup.log | tail -40
```

It takes 5–15 minutes the first time (it downloads Audacity, about 110 MB, and Whisper libraries). Run it in the background if your tool times out after 2 minutes, then read `~/icpc-setup.log`. It is safe to run again: finished parts are skipped.

The last block is `SUMMARY`. It ends with `SETUP_DONE` or `SETUP_INCOMPLETE`.

## Step 2. Hand the `NEEDS YOU` lines to the user

For every `NEEDS YOU` line, tell the user in one short line what to do, copying the command exactly. The usual ones:

| Line says | User does |
|---|---|
| `sudo apt update && sudo apt install -y ...` | **user** runs it in a terminal and types their computer password |
| `Sign in to Google Colab once` | **user** runs `colab sessions` in a terminal and finishes the Google sign-in in the browser |
| `Close Audacity` | **user** closes Audacity |
| `Install Homebrew` (macOS) | **user** installs it from https://brew.sh |

When the user says it is done, rerun Step 1. Repeat until it prints `SETUP_DONE`.

## Step 3. Check Audacity and its MCP

1. Start Audacity 3 once and leave it open: Linux/WSL `audacity3 &`; macOS `open -a Audacity` (or `Audacity3` if the summary said so).
2. Check the bridge is up:
   ```bash
   ls /tmp/audacity_script_pipe.to.$(id -u) /tmp/audacity_script_pipe.from.$(id -u)
   ```
   Both files listed → good. Missing → Audacity: Edit > Preferences > Modules > `mod-script-pipe` > Enabled (**user** clicks), restart Audacity, check again.
3. The new `audacity` MCP tools load only in a new session. Tell the user: "Restart Claude Code / Antigravity once so the Audacity tools load." In the new session the tools are named `mcp__audacity__*` (Claude Code) or `audacity` (Antigravity).

## Step 4. Final check

```bash
export PATH="$HOME/.local/bin:$PATH"
ffmpeg -version | head -1 && node --version && ~/.icpc-venv/bin/python -c "import PIL, numpy, pymupdf, faster_whisper, gdown; print('python ok')" && colab sessions 2>&1 | tail -1
```

All four print without an error → setup is done.

## Step 5. Hand over

Tell the user, in short lines:
1. `Setup done` or the items still open.
2. "Restart Claude Code / Antigravity once so the Audacity tools load."
3. What they can ask for now: session slides (`icpc-session-deck`), photo frames (`icpc-photo-frame`), certificates (`icpc-certificate`), session video edits (`icpc-lesson-video`), event reels (`icpc-event-reel`).
