---
name: icpc-lesson-video
description: Edit full ICPC HUE training recordings into chaptered videos with clear screen-share framing, clean speech, and bilingual blue motion graphics. Also use for focused recuts, audio cleanup, or chapter updates.
---

# ICPC HUE Lesson Video Editing

For a full edit, deliver a clean 1080p MP4 and a YouTube-ready chapter list derived from the final timeline. For a revision, use the existing project or master and work on the part the user asked to change. Preserve the source recording.

## Edit decisions

- **Framing.** Inspect frames from the beginning, middle, end, and layout changes. Crop Meet tiles and black bars where possible while keeping the instructor's code, slides, and cursor readable. The crop in the template is for one 1280×720 Meet layout. A clean 16:9 screen recording can use the full image. If the shared screen moves or changes size, preview each distinct layout and handle those sections individually.
- **Cuts.** Use a transcript, silence scan, and playback around candidate cuts. Waiting, mic checks, glitches, and duplicate explanations are candidates. Keep pauses used for solving, relevant audience questions, and enough time to read the screen. Preserve speech and code continuity at every cut. If an ambiguous removal would change the lesson, keep that material or raise the specific choice with the user. Keep recordings and transcripts local unless the user approves a cloud service.
- **Chapters and graphics.** Name chapters from actual teaching transitions and verify their start times in the finished cut. Use the ICPC HUE navy and sky-blue overview, title cards, and bilingual lower thirds where they help orient viewers. Check Arabic shaping and keep graphics clear of code and captions. Reference the [video design system](./references/design-system.md) and [visual examples](./references/visual-examples.png).
- **Audio.** Listen to representative speech and listen across edits. Use the supplied cleanup chain as a baseline and adjust to the recording. Keep voices clear and transitions unobtrusive. Aim for roughly `-16 LUFS` on the mastered voice track and `-1.5 dBTP` peak.
- **Privacy.** Check for participant names, tiles, private messages, and unintended desktop content. Crop or mask them where practical and flag any remaining instances before a shareable handoff.

## Production tools

Use the [rendering reference](./references/rendering.md) for commands and the timeline fields. The kit uses HyperFrames for the short graphics and FFmpeg for the long recording, audio and assembly. Work in a folder per recording and use a short preview when checking a new crop, title, or audio treatment before a long render.

## Delivery

For a full edit, hand over the MP4 and `chapters.txt`. Check the finished video for decode errors, sync drift, chapter accuracy, framing, privacy, and intelligible speech. The automated audit helps find technical issues and produces previews. Watch representative playback and edit points to evaluate cuts and audio. Report any limitation that affects what the teammate can publish.
