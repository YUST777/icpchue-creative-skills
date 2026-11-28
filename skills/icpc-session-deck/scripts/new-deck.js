// ICPC HUE session deck starter. Copy this file into the work folder as session-NN.js, then fill it in.
// Run:  SKILL=/path/to/icpc-session-deck node session-NN.js out/ICPC-HUE-Session-NN-Topic.pptx
const path = require("path");
if (!process.env.SKILL) throw new Error("Set SKILL to the icpc-session-deck folder: SKILL=/abs/path/icpc-session-deck node session-NN.js out.pptx");
const SKILL = path.resolve(process.env.SKILL);
const D = require(path.join(SKILL, "scripts/lib"))({
  title: "ICPC HUE — Session NN: Topic",             // EDIT
  sections: ["Start", "Topic A", "Topic B", "Wrap-up"], // EDIT: one per divider, same names as frame(..., section, ...)
});
const { anim, addAnimations } = require(path.join(SKILL, "scripts/anim"));
const { C, T, MONO, frame, card, code, rows, divider, table, cells, compare } = D;

// 1. Cover. Use size: 50 when a title line is longer than ~16 characters.
D.cover({ session: "NN", level: "0", lines: ["Topic", "Line two"], sub: "Part one · part two · part three", foot: "Season 2027" });

// 2. Agenda: one row per instructor outline item, in the instructor's order.
{
  const s = frame("LIGHT", "Start", "Today", "Today's plan", "");
  const items = [
    ["Topic A", "One line from the instructor's outline"],
    ["Topic B", "One line from the instructor's outline"],
  ];
  rows(s, 0.6, 2.75, 12.1, items, false, Math.min(1.0, 4.2 / items.length));
}

// 3. One divider per section, numbered 00, 01, 02 ...
divider("Topic A", "00", "Topic A", "Short subtitle");

// 4. Concept slide: code left, numbered notes right. Prefix a code line with ! to highlight it in yellow.
{
  const s = frame("DARK", "Topic A", "Kicker", "Slide title", "One-line subtitle");
  code(s, 0.6, 2.6, 7.4, 4.2, "int a[5] = {1, 2, 3, 4, 5};\n!cout << a[0];   // 1", { fill: C.CARD2, size: 15 });
  rows(s, 8.4, 2.7, 4.33, [["Point", "What the instructor says about it"]], true, 1.2);
}

// 5. Click-by-click reveal: wrap the slide with anim(), raise s.step before each group.
{
  const s = anim(frame("LIGHT", "Topic A", "Step by step", "Walkthrough", ""));
  cells(s, 0.6, 2.7, [2, 4, 1, 5, 3], [["1", "2", "3", "4", "5"]]);       // visible at once
  s.step = 1; cells(s, 0.6, 4.2, [2, 6, 7, 12, 15], null, { hi: [2] });    // click 1
  s.step = 2; code(s, 0.6, 5.6, 7.0, 1.0, "pre[i] = pre[i - 1] + a[i];");  // click 2
}

// 6. Audience question: question on the slide, answer only in speaker notes.
{
  const s = frame("LIGHT", "Topic B", "Quick check", "What is the output?", "");
  code(s, 0.6, 2.6, 7.4, 3.0, "int x = 7;\ncout << x / 2 << ' ' << x % 2;", { size: 18 });
  s.addNotes("Answer (for the trainer): 3 1");
}

D.closing();
const OUT = process.argv[2] || "deck.pptx";
D.save(OUT).then(() => addAnimations(OUT)); // addAnimations is a no-op for slides without anim()
