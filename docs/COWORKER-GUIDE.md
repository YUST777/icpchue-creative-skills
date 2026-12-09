# ICPC HUE Creative Team Guide

Install the plugin first (see the [README](../README.md)).

## First time on a new computer: set everything up

On Windows, first install WSL (Ubuntu) as in [WINDOWS.md](WINDOWS.md), steps 1 and 2.

Paste this once. The agent installs every tool the four skills need (ffmpeg, Node 22, LibreOffice, Python packages, fonts, the Google Colab CLI, Audacity 3 and its MCP) and tells you the few things only you can do (your computer password, the Google sign-in for Colab):

> Use `icpc-setup` to set up this computer for all ICPC HUE creative skills. Do every step yourself and only stop for things that need me, like my password or a sign-in. Keep going until it says SETUP_DONE.

When it finishes, restart Claude Code or Antigravity once so the Audacity tools load.

## Daily prompts

Paste one of the prompts below and change the file names. The agent follows the skill step by step, checks the result, and ends with a short handoff: what it made, and any questions.

## Session PowerPoint

> Use `icpc-session-deck`. Session 06, Level 0, title "Time Complexity & Ad-hoc". The instructor's outline, code, whiteboard photos and voice notes are in `session-materials/`. Save the deck in `out/`.

What to send the agent:
- The instructor's outline (text or photo), all `.cpp` files, whiteboard photos, voice notes, problem links.
- Session number, level and title.

What you get: an editable `.pptx`, and a list of questions for the instructor if something was unclear. Open it in PowerPoint slideshow mode once to check the click animations.

Small change: "Use `icpc-session-deck`. In `out/session-06.pptx`, slide 12, change the example to a = {3, 1, 4}."

[Sample slides](../skills/icpc-session-deck/references/visual-examples.png)

## Blue event photo frame

> Use `icpc-photo-frame` on `raw_photos/`. Save to `framed_photos/`. For social media. Badges: IMG_001.jpg = 1ST PLACE / Team 2MA, IMG_002.jpg = 2ND PLACE / Team El5odr.

What to send: the photo folder, whether it's for social media or print, and the exact file name for every badge. No badge list = clean frames only.

What you get: framed copies (originals untouched) and a list of anything skipped or unmatched.

[Before and after](../skills/icpc-photo-frame/references/visual-examples.png)

## Certificates of Appreciation

> Use `icpc-certificate` with `roster.csv`. Date: "17 October 2026". Save to `certificates_out/`.

What to send: a `roster.csv` (columns: `name,role,text` where `text` is `contestant`, `coach`, `supervisor`, or `general`) — or paste the names and roles in chat — plus the date and signer if different from the default Dean.

What you get: per-person print-ready A4 landscape vector PDFs, 600 DPI PNGs, and one combined `all-certificates.pdf`.

Small change: "Use `icpc-certificate`. Fix row 7 in `roster.csv` to 'Ahmed Mostafa', delete the old file for row 7, and regenerate only row 7 into `certificates_out/`."

[Sample certificate](../skills/icpc-certificate/references/visual-examples.png)

## Full session video

> Use `icpc-lesson-video` to edit this recording: https://drive.google.com/file/d/XXXX/view. Session #06, "Time Complexity & Ad-hoc". The agenda is in `outline.md`.

What to send: the recording (a file path, or a Drive link set to "Anyone with the link"), session number and title, the agenda if you have it, and any part you want kept or removed.

Once per computer: sign in to the Colab CLI (`colab sessions` must work; see `colab readme`, "Authentication"). The agent transcribes on Colab's free GPU with Whisper large-v3. Without Colab it transcribes on the laptop, slower.

What you get: `session_final.mp4`, the YouTube chapter list as text, and a list of moments the agent kept because it was unsure. Watch the cuts it lists before uploading.

Small change: "Use `icpc-lesson-video` in `edits/session06`. Rename chapter 3 to 'Prefix Sum' and re-render."

[Video examples](../skills/icpc-lesson-video/references/visual-examples.png)

## Event reel (like the Orientation Day reel)

> Use `icpc-event-reel` on `event_photos/`. Event: "Orientation Day", Horus University – Egypt · 17.10.2026. Sections: the hall, the faculty speakers (Prof. Dr. Hossam El-Din Mostafa · Dean), the talks, TOP 5 teams ECPC 2026, 16 teams certificates, group photo last. Music: `music.mp3`.

What to send: raw photos (not already framed), event title, place and date, the names and titles of people who speak, any numbers (top 5, 16 teams), and a music file.

What you get: a 1080×1920 MP4, 30–60 s, and a list of names or numbers still missing.

[Reel frames](../skills/icpc-event-reel/references/visual-examples.jpg)
