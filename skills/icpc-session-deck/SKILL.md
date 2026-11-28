---
name: icpc-session-deck
description: Create or revise editable ICPC HUE training PowerPoints in the season's navy, cool white, and yellow style using instructor notes, code, whiteboard sketches, and contest problems.
---

# ICPC HUE Session PowerPoints

Make the deck the instructor can teach from. Match the session's level, topic order, examples, and amount of detail to the material provided. Use the current session brief for content and a recent approved ICPC HUE deck for visual style.

## Choose what belongs on slides

- **Instructor outline and code.** Align the slides with the outline and preserve the instructor's examples, indexing, and intended exercises. Separate slide-ready excerpts from setup boilerplate. Check outputs, complexity claims, and edge cases against the actual code. Flag a meaningful conflict in the material and keep moving on the parts you can verify.
- **Whiteboard, voice notes, or screenshots.** Carry over the values, labels, and sequence that matter. Rebuild readable diagrams as editable cells or shapes. Keep original problem screenshots when the instructor wants the statement as shown, and crop them to the useful content. Flag illegible or unavailable details.
- **Practice and demonstrations.** Keep audience prompts visible and put verified answers in speaker notes or a requested reveal. Link the official problem when supplied. Use click reveals when seeing intermediate states helps explain an operation. A compact static example is often enough.
- **Revisions.** Start from the deck the user names. Preserve the section order and slide style unless the user asks for a change. Inspect the surrounding slides and retest any animation touched by the edit.

## ICPC HUE look

Use 16:9, the ICPC HUE marks, navy and cool white surfaces, and yellow for meaningful emphasis such as an active cell or line of code. Use Noto Sans for slide text and Courier New for editable C++. Choose light and dark slides around teaching sections and fit the cover, dividers, and closing to the scope. Set Arabic text right-to-left and keep code, indices, and URLs left-to-right.

[Visual examples](./references/visual-examples.png) show the intended look. Use the [design system and component API](./references/design-system.md) for layout measurements, brand assets, and the packaged PowerPoint tooling. The [Strings & Functions example](./references/example-session-04.js) is runnable. The [Ad-Hoc example](./references/example-session-05.js) shows how to present stepwise diagrams and uses separately supplied screenshots.

## Delivery

Return the editable PPTX. Render the deck and inspect every slide for blank pages, clipped or wrapped code, unreadable screenshots, and misplaced diagrams. Check Arabic punctuation alongside Latin names and numbers. Play a changed reveal in a viewer that supports PowerPoint animations when available. A static preview checks layout. If animation playback could not be checked, say so at handoff.
