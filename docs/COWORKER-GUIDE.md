# ICPC HUE Creative Team Guide

Install the plugin first (see the [README](../README.md)). Then paste one of the prompts below and change the file names. The agent follows the skill step by step, checks the result, and ends with a short handoff: what it made, and any questions.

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

## Full session video

> Use `icpc-lesson-video` to edit `session_raw.mp4`. Session #06, "Time Complexity & Ad-hoc". The agenda is in `outline.md`.

What to send: the recording, session number and title, the agenda if you have it, and any part you want kept or removed.

What you get: `session_final.mp4`, the YouTube chapter list as text, and a list of moments the agent kept because it was unsure. Watch the cuts it lists before uploading.

Small change: "Use `icpc-lesson-video` in `edits/session06`. Rename chapter 3 to 'Prefix Sum' and re-render."

[Video examples](../skills/icpc-lesson-video/references/visual-examples.png)
