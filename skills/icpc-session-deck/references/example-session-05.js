// ICPC HUE — Session 05: Time Complexity & ADHOCS — Karen & Coffee (CF 816B).
// Content is only the instructor's notes (steps 1-4), the blue-pen drawings and the instructor's code.
// Usage: node references/example-session-05.js output.pptx [screenshot dir, default: references/example-05-screenshots]
const fs = require("fs");
const path = require("path");
const screenshots = process.argv[3] || path.join(__dirname, "example-05-screenshots");
const screenshotFiles = [
  "ch-A.png", "ch-C.png", "ch-D.png", "ch-E.png",
  "cf816b-legend.png", "cf816b-example.png",
];
if (!screenshots || screenshotFiles.some(file => !fs.existsSync(path.join(screenshots, file)))) {
  console.error("Supply the original screenshot directory as the third command argument.");
  console.error("Required files: " + screenshotFiles.join(", "));
  process.exit(1);
}
const D = require("../scripts/lib")({
  title: "ICPC HUE — Session 05: Time Complexity & ADHOCS",
  sections: ["Start", "Game", "Functions", "Prefix Sum & Difference Array", "Karen & Coffee", "Wrap-up"],
});
const { pres, C, T, MONO, frame, card, code, cells, divider } = D;
const { anim, addAnimations } = require("../scripts/anim");

// The instructor's drawing: temperatures 90..100.
const TEMPS = [90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100];
const CNT = [0, 1, 2, 2, 2, 1, 1, 2, 1, 1, 0];
const PRE = [0, 0, 1, 2, 3, 3, 3, 4, 4, 4, 4];
const GOOD = [2, 3, 4, 7];

D.cover({ session: "05", level: "0", lines: ["Time Complexity", "& ADHOCS"], sub: "Functions game · prefix sum · difference array · Karen & Coffee", foot: "Season 2027", size: 50 });

// ---------- Game: the instructor's 10 "Find the Output" challenges ----------
{ // Game title slide, right-to-left like the Arabic title
  const s = anim(pres.addSlide({ masterName: "PLAIN", sectionTitle: "Game" }));
  s.addImage({ path: D.LOGO, x: 0.6, y: 0.3, w: 0.64, h: 0.42 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.93, y: 1.55, w: 2.8, h: 0.44, fill: { color: C.YEL }, rectRadius: 0.22, line: { color: C.YEL } });
  s.addText("FIND THE OUTPUT", T({ x: 9.93, y: 1.55, w: 2.8, h: 0.44, align: "center", valign: "middle", fontSize: 13, bold: true, charSpacing: 2, color: C.INK }));
  s.addText("هنلعب لعبة مع بعض", T({ x: 0.6, y: 2.2, w: 12.13, h: 1.4, align: "right", valign: "middle", rtlMode: true, lang: "ar-EG", fontSize: 66, bold: true, color: C.WHITE }));
  s.addText("10 challenges · what does the code print?", T({ x: 0.6, y: 3.65, w: 12.13, h: 0.5, align: "right", fontSize: 20, color: C.SOFT }));
  // 10 challenge chips, numbered right to left, coloured by level
  const LV = [[C.YEL, C.INK], [C.BLUE, C.WHITE], ["7C5CFF", C.WHITE]];
  const lvOf = (i) => (i < 4 ? 0 : i < 7 ? 1 : 2), d = 0.95, gap = 0.27;
  for (let i = 0; i < 10; i++) {
    s.step = lvOf(i) + 1;
    const x = 12.73 - d - i * (d + gap), [f, ink] = LV[lvOf(i)];
    s.addShape(pres.shapes.OVAL, { x, y: 4.75, w: d, h: d, fill: { color: f }, line: { color: f } });
    s.addText(String(i + 1), T({ x, y: 4.75, w: d, h: d, align: "center", valign: "middle", fontSize: 26, bold: true, color: ink }));
  }
  [["Level 1 · Basic Functions", 0, 4], ["Level 2 · Function Behavior", 4, 3], ["Level 3 · Tricky", 7, 3]].forEach(([t, a, n], k) => {
    s.step = k + 1;
    const right = 12.73 - a * (d + gap), w = n * (d + gap) - gap;
    s.addText(t, T({ x: right - w, y: 5.85, w, h: 0.35, align: "center", fontSize: 13, bold: true, color: LV[k][0] === C.YEL ? C.YEL : k === 1 ? "8FB0FF" : "B9A8FF" }));
  });
}

const LEVELS = ["Level 1 — Basic Functions", "Level 2 — Understanding Function Behavior", "Level 3 — Tricky Questions"];
[
  [0, "int add(int a, int b) {\n    return a + b;\n}\n\nint main() {\n    cout << add(5, 7);\n}", "12"],
  [0, "int square(int x) {\n    return x * x;\n}\n\nint main() {\n    cout << square(4) + square(3);\n}", "25"],
  [0, "int mx(int a, int b) {\n    if (a > b) return a;\n    return b;\n}\n\nint main() {\n    cout << mx(10, 6);\n}", "10"],
  [0, "void print(int n) {\n    for (int i = 1; i <= n; i++)\n        cout << i << \" \";\n}\n\nint main() {\n    print(4);\n}", "1 2 3 4"],
  [1, "int fact(int n) {\n    if (n == 0) return 1;\n    return n * fact(n - 1);\n}\n\nint main() {\n    cout << fact(4);\n}", "24"],
  [1, "void swap_(int &a, int &b) {\n    int t = a; a = b; b = t;\n}\n\nint main() {\n    int x = 5, y = 9;\n    swap_(x, y);\n    cout << x << \" \" << y;\n}", "9 5"],
  [1, "int sumTo(int n) {\n    int s = 0;\n    for (int i = 1; i <= n; i++)\n        s += i;\n    return s;\n}\n\nint main() {\n    cout << sumTo(5);\n}", "15"],
  [2, "bool isEven(int n) {\n    return n % 2 == 0;\n}\n\nint main() {\n    cout << isEven(7) << \" \"\n         << isEven(10);\n}", "0 1"],
  [2, "int gcd(int a, int b) {\n    if (b == 0) return a;\n    return gcd(b, a % b);\n}\n\nint main() {\n    cout << gcd(24, 18);\n}", "6"],
  [2, "int power(int a, int b) {\n    int r = 1;\n    for (int i = 0; i < b; i++)\n        r *= a;\n    return r;\n}\n\nint main() {\n    cout << power(2, 5);\n}", "32"],
].forEach(([lv, src, ans], i) => {
  const s = frame("DARK", "Game", `Challenge ${i + 1} / 10`, "What is the output?", "");
  code(s, 0.6, 2.2, 8.3, 4.75, src, { fill: C.CARD2, size: 20 });
  card(s, 9.3, 2.2, 3.43, 4.75, C.CARD2);
  s.addText(`LEVEL ${lv + 1}`, T({ x: 9.6, y: 2.5, w: 2.9, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.YEL }));
  s.addText(LEVELS[lv].split(" — ")[1], T({ x: 9.6, y: 2.85, w: 2.9, h: 0.9, fontSize: 18, bold: true, color: C.WHITE, valign: "top" }));
  s.addText(String(i + 1), T({ x: 9.6, y: 4.6, w: 2.9, h: 1.4, fontSize: 88, bold: true, color: C.YEL }));
  s.addText("of 10", T({ x: 9.6, y: 6.0, w: 2.9, h: 0.4, fontSize: 16, color: C.SOFT }));
  s.addNotes(`Answer (for the trainer): ${ans}`);
});

// ---------- Functions: top part of the instructor's infographic only ----------
{
  const s = anim(frame("LIGHT", "Functions", "Functions", "What is a Function?", ""));
  s.addText([
    { text: "A " }, { text: "function", options: { bold: true, color: C.BLUE } },
    { text: " is a reusable block of code that performs a specific task. It can take input (parameters), do some work, and optionally return a result." },
  ], T({ x: 0.6, y: 2.4, w: 6.6, h: 2.4, fontSize: 22, color: C.INK, valign: "top" }));
  card(s, 7.7, 2.4, 5.03, 3.9, C.NAVY);
  s.addText("WHY USE FUNCTIONS?", T({ x: 8.0, y: 2.7, w: 4.5, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.YEL }));
  ["Break the problem into smaller parts.", "Reuse code and avoid repetition.", "Make the code cleaner and easier to maintain."].forEach((t, i) => {
    s.step = i + 1;
    const y = 3.2 + i * 0.95;
    s.addShape(pres.shapes.OVAL, { x: 8.0, y: y + 0.05, w: 0.42, h: 0.42, fill: { color: C.GREEN }, line: { color: C.GREEN } });
    s.addText("✓", T({ x: 8.0, y: y + 0.05, w: 0.42, h: 0.42, align: "center", valign: "middle", fontSize: 16, bold: true, color: C.WHITE }));
    s.addText(t, T({ x: 8.6, y, w: 3.9, h: 0.8, fontSize: 17, color: C.WHITE, valign: "top" }));
  });
}

{
  const s = anim(frame("LIGHT", "Functions", "Functions", "Function in Programming (C++)", ""));
  const cw = 26 * 0.6 / 72, tx = 0.95; // Courier New char width at 26pt
  code(s, 0.6, 3.05, 6.9, 1.85, "int sum(int a, int b) {\n    return a + b;\n}", { size: 26 });
  const pill = (lab, x, w, y, col, ink, toX, toY) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.42, fill: { color: col }, rectRadius: 0.1, line: { color: col } });
    s.addText(lab, T({ x, y, w, h: 0.42, align: "center", valign: "middle", fontSize: 13, bold: true, color: ink }));
    const fx = x + w / 2, fy = toY > y ? y + 0.42 : y;
    s.addShape(pres.shapes.LINE, { x: Math.min(fx, toX), y: Math.min(fy, toY), w: Math.max(Math.abs(toX - fx), 0.001), h: Math.abs(toY - fy), flipH: toX < fx, flipV: toY < fy, line: { color: col, width: 2, endArrowType: "triangle" } });
  };
  s.step = 1; pill("Return Type", 0.6, 1.55, 2.3, "7C5CFF", C.WHITE, tx + 1.5 * cw, 3.3);
  s.step = 2; pill("Function Name", 2.35, 1.8, 2.3, C.BLUE, C.WHITE, tx + 5.5 * cw, 3.3);
  s.step = 3; pill("Parameters (Input)", 4.4, 2.4, 2.3, C.GREEN, C.WHITE, tx + 13.5 * cw, 3.3);
  s.step = 4; pill("Return Value (Output)", 2.6, 2.6, 5.4, "E11D74", C.WHITE, tx + 13 * cw, 4.25);
  s.step = 5;
  s.addText("USING THE FUNCTION", T({ x: 8.0, y: 2.65, w: 4.7, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.BLUE }));
  code(s, 8.0, 3.05, 4.73, 1.85, "int main() {\n    int x = sum(3, 5);  // x = 8\n    cout << x;\n}", { size: 14 });
}

{
  const s = anim(frame("LIGHT", "Functions", "Functions", "Function in Mathematics", "A function represents a mapping from an input value to an output value using a rule."));
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 2.55, w: 5.6, h: 1.0, fill: { color: "FFF8DB" }, rectRadius: 0.12, line: { color: C.YEL, width: 2.5 } });
  s.addText([{ text: "f(x) = x" }, { text: "2", options: { superscript: true } }, { text: " + 2x + 1" }], T({ x: 0.6, y: 2.55, w: 5.6, h: 1.0, align: "center", valign: "middle", fontFace: MONO, fontSize: 30, bold: true, color: C.INK }));
  [["Input:", " x"], ["Rule:", " square it, add 2x, then add 1"], ["Output:", " f(x)"]].forEach(([k, v], i) => {
    s.addShape(pres.shapes.OVAL, { x: 0.65, y: 4.0 + i * 0.55 + 0.12, w: 0.16, h: 0.16, fill: { color: "7C5CFF" }, line: { color: "7C5CFF" } });
    s.addText([{ text: k, options: { bold: true } }, { text: v }], T({ x: 0.95, y: 4.0 + i * 0.55, w: 5.3, h: 0.42, fontSize: 18, color: C.INK, valign: "middle" }));
  });
  s.step = 1;
  card(s, 6.8, 2.55, 5.93, 1.6, C.NAVY);
  s.addText("EXAMPLE", T({ x: 7.1, y: 2.75, w: 5, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.YEL }));
  s.addText([{ text: "f(3) = 3" }, { text: "2", options: { superscript: true } }, { text: " + 2(3) + 1 = 9 + 6 + 1 = 16" }], T({ x: 7.1, y: 3.15, w: 5.5, h: 0.75, fontFace: MONO, fontSize: 18, bold: true, color: C.WHITE, valign: "middle" }));
  s.step = 2;
  card(s, 6.8, 4.45, 5.93, 2.1, C.WHITE);
  s.addText("THE ANALOGY", T({ x: 7.1, y: 4.65, w: 5, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.BLUE }));
  s.addText("A function in programming is like a mathematical function, but instead of a formula, it contains a block of code that performs a task.", T({ x: 7.1, y: 5.0, w: 5.4, h: 1.4, fontSize: 16, color: C.INK, valign: "top" }));
}

// ---------- Prefix sum & difference array: the instructor's outline ----------
divider("Prefix Sum & Difference Array", "01", "Prefix Sum & Difference Array", "Range sums and range updates");

// The instructor's challenge statements (assets/ch-A/C/D/E.png) with their own examples, 1-indexed.
const box = (s, x, y, w, h, v, fill, col = C.INK, fs = 22) => {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: "C9D1E3", width: 1 } });
  s.addText(String(v), T({ x, y, w, h, align: "center", valign: "middle", fontFace: MONO, fontSize: fs, bold: true, color: col }));
};
const row = (s, x, y, vals, o = {}) => vals.forEach((v, i) => box(s, x + i * (o.w || 1.0), y, o.w || 1.0, o.h || 0.7, v, (o.hi || []).includes(i) ? (o.hiFill || C.YEL) : C.WHITE, C.INK, o.fs || 20));
const idx = (s, x, y, from, n, w = 1.0) => { for (let i = 0; i < n; i++) s.addText(String(from + i), T({ x: x + i * w, y, w, h: 0.28, align: "center", fontFace: MONO, fontSize: 12, bold: true, color: C.BLUE })); };
const name = (s, t, x, y, h = 0.7, col = C.BLUE) => s.addText(t, T({ x, y, w: 0.9, h, fontFace: MONO, fontSize: 20, bold: true, color: col, valign: "middle" }));
const bar = (s, x, y, w, lab, col = C.BLUE) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.05, y, w: w - 0.1, h: 0.38, fill: { color: col }, rectRadius: 0.1, line: { color: col } });
  s.addText(lab, T({ x: x + 0.05, y, w: w - 0.1, h: 0.38, align: "center", valign: "middle", fontFace: MONO, fontSize: 13, bold: true, color: C.WHITE }));
};
const stmt = (s, k, h = 4.85) => { // the instructor's problem screenshot, left side
  const [iw, ih] = { A: [1675, 1885], C: [1675, 1667], D: [1675, 1924], E: [1675, 1698] }[k];
  let w = h * iw / ih; if (w > 4.4) { w = 4.4; h = w * ih / iw; }
  s.addShape(pres.shapes.RECTANGLE, { x: 0.54, y: 2.09, w: w + 0.12, h: h + 0.12, fill: { color: C.WHITE }, line: { color: C.LINE, width: 1 } });
  s.addImage({ path: path.join(screenshots, `ch-${k}.png`), x: 0.6, y: 2.15, w, h, altText: `Challenge ${k} statement` });
  return 0.6 + w + 0.5;
};
const A = [2, 4, 1, 5, 3]; // challenge A example

{ // 1.i sum from 0 to k
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Challenge", "Sum of the subarray from 0 to k", "You are given an array of n numbers, find the sum of subarray from 0 to k."));
  const X = 2.0;
  idx(s, X, 2.6, 0, 5); name(s, "a", 0.9, 2.95); row(s, X, 2.95, A);
  s.step = 1; row(s, X, 2.95, A.slice(0, 3), { hi: [0, 1, 2] }); bar(s, X, 3.85, 3.0, "k = 2");
  s.step = 2; s.addText("sum = 2 + 4 + 1 = 7", T({ x: X, y: 4.55, w: 8, h: 0.6, fontFace: MONO, fontSize: 24, bold: true, color: C.INK }));
}

{ // A. Range Sum Queries
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Challenge A", "Range Sum Queries", ""));
  const X = stmt(s, "A") + 0.7, w = 1.0;
  idx(s, X, 2.2, 1, 5); name(s, "a", X - 0.8, 2.5); row(s, X, 2.5, A);
  [[1, 3, "2 + 4 + 1 = 7"], [2, 4, "4 + 1 + 5 = 10"], [3, 5, "1 + 5 + 3 = 9"]].forEach(([l, r, t], q) => {
    s.step = q + 1;
    const y = 3.45 + q * 0.95;
    bar(s, X + (l - 1) * w, y, (r - l + 1) * w, `${l} ${r}`, [C.BLUE, C.GREEN, "7C5CFF"][q]);
    s.addText(t, T({ x: X, y: y + 0.4, w: 5.5, h: 0.4, fontFace: MONO, fontSize: 16, bold: true, color: C.INK, valign: "middle" }));
  });
  s.step = 4;
  card(s, X - 0.8, 6.3, 12.73 - X + 0.8, 0.75, C.NAVY);
  s.addText("A loop per query: O(n · q)", T({ x: X - 0.55, y: 6.3, w: 7, h: 0.75, fontSize: 18, bold: true, color: C.WHITE, valign: "middle" }));
}

{ // what is prefix sum
  const PRE = [0, 2, 6, 7, 12, 15];
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Prefix sum", "What is the prefix sum?", "pre[i] = a[1] + a[2] + … + a[i],  pre[0] = 0"));
  const X = 2.0;
  idx(s, X + 1, 2.45, 1, 5); name(s, "a", 0.9, 2.8); row(s, X + 1, 2.8, A);
  idx(s, X, 3.75, 0, 6); name(s, "pre", 0.9, 4.05);
  PRE.forEach((v, i) => {
    s.step = i + 1;
    box(s, X + i, 4.05, 1.0, 0.7, v, C.WHITE, C.INK, 20);
    s.addText(i ? `${PRE[i - 1]}+${A[i - 1]}` : "0", T({ x: X + i, y: 4.8, w: 1.0, h: 0.3, align: "center", fontFace: MONO, fontSize: 12, color: C.MUTED }));
  });
  s.step = 7;
  code(s, 0.6, 5.4, 7.0, 1.5, "pre[0] = 0;\nfor (int i = 1; i <= n; i++)\n    pre[i] = pre[i - 1] + a[i];", { size: 15 });
}

{ // why prefix sum: answer challenge A's queries
  const PRE = [0, 2, 6, 7, 12, 15];
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Prefix sum", "Why prefix sum?", "sum(l, r) = pre[r] - pre[l - 1]"));
  const X = 2.0;
  idx(s, X, 2.45, 0, 6); name(s, "pre", 0.9, 2.8); row(s, X, 2.8, PRE);
  [[1, 3, "pre[3] - pre[0] = 7 - 0 = 7"], [2, 4, "pre[4] - pre[1] = 12 - 2 = 10"], [3, 5, "pre[5] - pre[2] = 15 - 6 = 9"]].forEach(([l, r, t], q) => {
    s.step = q + 1;
    const y = 3.85 + q * 0.6;
    s.addText(`${l} ${r}`, T({ x: 0.9, y, w: 1.0, h: 0.45, fontFace: MONO, fontSize: 20, bold: true, color: C.BLUE, valign: "middle" }));
    s.addText(t, T({ x: X, y, w: 9, h: 0.45, fontFace: MONO, fontSize: 20, bold: true, color: C.INK, valign: "middle" }));
  });
  s.step = 4;
  card(s, 0.6, 6.05, 12.13, 0.85, C.NAVY);
  s.addText("Build pre once: O(n).  Every query after that: O(1).", T({ x: 0.9, y: 6.05, w: 11.6, h: 0.85, fontSize: 20, bold: true, color: C.WHITE, valign: "middle" }));
}

{ // C. Range Add – Single Update
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Challenge C", "Range Add – Single Update", ""));
  const X = stmt(s, "C") + 0.7;
  idx(s, X, 2.2, 1, 5); name(s, "a", X - 0.8, 2.5); row(s, X, 2.5, [1, 2, 3, 4, 5]);
  s.step = 1; bar(s, X + 1, 3.35, 3.0, "l=2  r=4  x=10", C.GREEN);
  s.step = 2; name(s, "a", X - 0.8, 3.95); row(s, X, 3.95, [1, 12, 13, 14, 5], { hi: [1, 2, 3] });
  s.step = 3;
  code(s, X - 0.8, 5.2, 12.73 - X + 0.8, 1.3, "for (int i = l; i <= r; i++)\n    a[i] += x;      // O(n)", { size: 15 });
}

{ // difference array, on challenge C's example
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Difference array", "What is the difference array?", "Update a range by marking only its two edges: d[l] += x, d[r + 1] -= x"));
  const X = 2.0, w = 0.95;
  idx(s, X, 2.4, 1, 6, w); name(s, "d", 0.9, 2.7); row(s, X, 2.7, [0, 0, 0, 0, 0, 0], { w });
  code(s, 8.4, 2.7, 4.33, 1.3, "d[l] += x;\nd[r + 1] -= x;  // O(1)", { size: 15 });
  s.step = 1; box(s, X + 1 * w, 2.7, w, 0.7, "+10", C.YEL, C.INK, 18);
  s.step = 2; box(s, X + 4 * w, 2.7, w, 0.7, "-10", C.YEL, C.INK, 18);
  s.step = 3; name(s, "+", 0.9, 3.9, 0.7, C.GREEN); row(s, X, 3.9, [0, 10, 10, 10, 0], { w, hi: [1, 2, 3], hiFill: "DCFCE7", fs: 18 });
  s.addText("prefix sum of d = what each a[i] gets", T({ x: 8.4, y: 3.9, w: 4.33, h: 0.7, fontSize: 15, bold: true, color: C.INK, valign: "middle" }));
  s.step = 4; name(s, "a", 0.9, 5.1); row(s, X, 5.1, [1, 12, 13, 14, 5], { w, hi: [1, 2, 3], fs: 18 });
  s.addText("a[i] + added  →  1 12 13 14 5", T({ x: 8.4, y: 5.1, w: 4.33, h: 0.7, fontSize: 15, bold: true, color: C.INK, valign: "middle" }));
}

{ // D. Multiple Range Updates
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Challenge D", "Multiple Range Updates", ""));
  const X = stmt(s, "D") + 0.6, w = 0.88, U = [[1, 3, 10], [2, 4, 5], [1, 2, 2]];
  const D = [[10, 0, 0, -10, 0, 0], [10, 5, 0, -10, -5, 0], [12, 5, -2, -10, -5, 0]];
  idx(s, X, 2.2, 1, 6, w); name(s, "d", X - 0.75, 2.5); row(s, X, 2.5, [0, 0, 0, 0, 0, 0], { w, fs: 17 });
  D.forEach((vals, i) => {
    s.step = i + 1;
    const [l, r, x] = U[i];
    row(s, X, 2.5, vals, { w, hi: [l - 1, r], fs: 17 });
    s.addText(`${l} ${r} ${x}`, T({ x: X + 6 * w + 0.15, y: 2.5 + i * 0.0, w: 1.3, h: 0.7, fill: { color: C.LIGHT }, fontFace: MONO, fontSize: 15, bold: true, color: C.BLUE, valign: "middle" }));
  });
  s.step = 4; name(s, "+", X - 0.75, 3.55, 0.7, C.GREEN); row(s, X, 3.55, [12, 17, 15, 5, 0], { w, hi: [0, 1, 2, 3, 4], hiFill: "DCFCE7", fs: 17 });
  s.step = 5; name(s, "a", X - 0.75, 4.6); row(s, X, 4.6, [13, 19, 18, 9, 5], { w, hi: [0, 1, 2, 3, 4], fs: 17 });
  s.addText("1 2 3 4 5  +  added", T({ x: X, y: 5.35, w: 5, h: 0.35, fontFace: MONO, fontSize: 13, color: C.MUTED }));
  s.step = 6;
  code(s, X - 0.75, 5.85, 12.73 - X + 0.75, 1.15, "d[l] += x;  d[r + 1] -= x;      // each op O(1)\nd[i] += d[i - 1];  a[i] += d[i]; // one pass", { size: 13 });
}

{ // E. Reconstruct Array from Difference
  const s = anim(frame("LIGHT", "Prefix Sum & Difference Array", "Challenge E", "Reconstruct Array from Difference", ""));
  const X = stmt(s, "E") + 0.6, DD = [2, 3, -1, 4, -2], AA = [2, 5, 4, 8, 6], w = 1.0;
  idx(s, X, 2.2, 1, 5); name(s, "d", X - 0.75, 2.5); row(s, X, 2.5, DD);
  name(s, "a", X - 0.75, 3.7);
  AA.forEach((v, i) => {
    s.step = i + 1;
    box(s, X + i * w, 3.7, w, 0.7, v, C.WHITE, C.INK, 20);
    s.addText(i ? `${AA[i - 1]}${DD[i] < 0 ? "" : "+"}${DD[i]}` : "d[1]", T({ x: X + i * w, y: 4.45, w, h: 0.3, align: "center", fontFace: MONO, fontSize: 12, color: C.MUTED }));
  });
  s.step = 6;
  code(s, X - 0.75, 5.2, 12.73 - X + 0.75, 1.0, "a[1] = d[1];\nfor (int i = 2; i <= n; i++)  a[i] = a[i - 1] + d[i];", { size: 14 });
}

{ // problems to solve with the audience
  const s = frame("DARK", "Prefix Sum & Difference Array", "Let's solve together", "Problems", "");
  [["HackerRank", "Array Manipulation", "https://www.hackerrank.com/challenges/crush/problem", "hackerrank.com/challenges/crush"],
   ["Codeforces 816B", "Karen and Coffee", "https://codeforces.com/problemset/problem/816/B", "codeforces.com/problemset/problem/816/B"]].forEach(([k, t, url, show], i) => {
    const x = 0.6 + i * 6.2;
    card(s, x, 2.4, 5.93, 2.6, C.CARD2);
    s.addText(String(i + 1), T({ x: x + 0.35, y: 2.65, w: 1, h: 0.8, fontSize: 40, bold: true, color: C.YEL }));
    s.addText(k.toUpperCase(), T({ x: x + 1.3, y: 2.7, w: 4.4, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.SOFT }));
    s.addText(t, T({ x: x + 1.3, y: 3.05, w: 4.4, h: 0.6, fontSize: 26, bold: true, color: C.WHITE }));
    s.addText([{ text: show, options: { color: C.YEL, hyperlink: { url } } }], T({ x: x + 0.35, y: 4.2, w: 5.3, h: 0.45, fontSize: 15 }));
  });
}

// Screenshots of the Codeforces statement (assets/cf816b-*.png).
const shot = (s, name, x, y, w, h) => {
  s.addShape(pres.shapes.RECTANGLE, { x: x - 0.06, y: y - 0.06, w: w + 0.12, h: h + 0.12, fill: { color: C.WHITE }, line: { color: C.LINE, width: 1 } });
  s.addImage({ path: path.join(screenshots, `cf816b-${name}.png`), x, y, w, h, altText: `Codeforces 816B ${name}` });
};

{
  const s = frame("LIGHT", "Karen & Coffee", "Problem", "Karen & Coffee", "[1200] on Codeforces · problem 816B");
  const lw = 7.3, lh = lw * 897 / 1587;
  shot(s, "legend", 0.6, 2.45, lw, lh);
  shot(s, "example", 8.25, 2.45, lh * 924 / 899, lh);
  s.addText([
    { text: "codeforces.com/problemset/problem/816/B", options: { color: C.BLUE, hyperlink: { url: "https://codeforces.com/problemset/problem/816/B" } } },
  ], T({ x: 0.6, y: 6.8, w: 8, h: 0.4, fontSize: 16 }));
}

{
  const s = anim(frame("LIGHT", "Karen & Coffee", "Steps 1 + 2", "Read the input, make a difference array", ""));
  code(s, 0.6, 2.3, 5.6, 1.85, "int n, k, q; cin >> n >> k >> q;\nwhile (n--) {\n    int a, b; cin >> a >> b;\n    v[a]++;  v[b + 1]--;\n}", { size: 14 });
  // The overlap sketch from the top of the instructor's page.
  {
    const x0 = 6.6, w = 0.55, y0 = 2.3;
    [["91 94", 1, 4], ["92 97", 2, 7], ["97 99", 7, 9]].forEach(([lab, a, b], r) => {
      s.step = r + 1;
      const y = y0 + r * 0.5;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0 + a * w + 0.03, y, w: (b - a + 1) * w - 0.06, h: 0.4, fill: { color: C.BLUE }, rectRadius: 0.08, line: { color: C.BLUE } });
      s.addText(lab, T({ x: x0 + a * w + 0.03, y, w: (b - a + 1) * w - 0.06, h: 0.4, align: "center", valign: "middle", fontFace: MONO, fontSize: 12, bold: true, color: C.WHITE }));
    });
    s.step = 0;
    s.addShape(pres.shapes.LINE, { x: x0, y: y0 + 1.55, w: w * 11, h: 0, line: { color: C.INK, width: 1.25 } });
  }
  const x0 = 2.6, w = 0.92, h = 0.55;
  TEMPS.forEach((t, i) => s.addText(String(t), T({ x: x0 + i * w, y: 4.45, w, h: 0.3, align: "center", fontFace: MONO, fontSize: 12, bold: true, color: C.BLUE })));
  [
    ["91 94", [0, 1, 0, 0, 0, -1, 0, 0, 0, 0, 0], [1, 5]],
    ["92 97", [0, 1, 1, 0, 0, -1, 0, 0, -1, 0, 0], [2, 8]],
    ["97 99", [0, 1, 1, 0, 0, -1, 0, 1, -1, 0, -1], [7, 10]],
  ].forEach(([lab, vals, hi], r) => {
    s.step = r + 1;
    const y = 4.8 + r * 0.72;
    s.addText(lab, T({ x: 0.6, y, w: 1.9, h, fontFace: MONO, fontSize: 15, bold: true, color: C.INK, valign: "middle" }));
    cells(s, x0, y, vals.map((v) => (v ? v : "")), null, { w, h, fs: 16, hi });
  });
}

{
  const s = anim(frame("LIGHT", "Karen & Coffee", "Step 3", "Make prefix sum array to avoid TLE", ""));
  code(s, 0.6, 2.35, 7.6, 1.35, "v[i] += v[i - 1];\npre[i] = pre[i - 1] + (v[i] >= k ? 1 : 0);", { size: 15 });
  const x0 = 1.5, w = 0.98;
  TEMPS.forEach((t, i) => s.addText(String(t), T({ x: x0 + i * w, y: 3.95, w, h: 0.3, align: "center", fontFace: MONO, fontSize: 12, bold: true, color: C.BLUE })));
  s.step = 1;
  s.addText("v", T({ x: 0.6, y: 4.3, w: 0.8, h: 0.7, fontFace: MONO, fontSize: 22, bold: true, color: C.MUTED, valign: "middle" }));
  cells(s, x0, 4.3, CNT, null, { w, h: 0.7, fs: 20, hi: GOOD });
  s.step = 2;
  GOOD.forEach((i) => s.addText("↓", T({ x: x0 + i * w, y: 5.0, w, h: 0.4, align: "center", fontSize: 20, bold: true, color: C.YEL })));
  s.step = 3;
  s.addText("pre", T({ x: 0.6, y: 5.45, w: 0.9, h: 0.75, fontFace: MONO, fontSize: 22, bold: true, color: C.BLUE, valign: "middle" }));
  cells(s, x0, 5.45, PRE, [TEMPS.map((_, i) => i)], { w, h: 0.75 });
}

{
  const s = anim(frame("LIGHT", "Karen & Coffee", "Step 4", "Print the answers", ""));
  shot(s, "example", 7.85, 2.35, 4.6 * 924 / 899, 4.6);
  code(s, 0.6, 2.35, 6.8, 1.35, "int l, r; cin >> l >> r;\ncout << pre[r] - pre[l - 1] << endl;", { size: 15 });
  [["92 94", "3 - 0 = 3"], ["93 97", "4 - 1 = 3"], ["95 96", "3 - 3 = 0"], ["90 100", "4 - 0 = 4"]].forEach(([q, a], i) => {
    s.step = i + 1;
    const y = 4.1 + i * 0.7;
    s.addText(q, T({ x: 0.6, y, w: 2.0, h: 0.55, fontFace: MONO, fontSize: 20, bold: true, color: C.BLUE, valign: "middle" }));
    s.addText(a, T({ x: 2.8, y, w: 4.0, h: 0.55, fontFace: MONO, fontSize: 20, bold: true, color: C.INK, valign: "middle" }));
  });
}

{
  const s = frame("DARK", "Karen & Coffee", "Karen & Coffee · code", "solve()", "");
  code(s, 0.6, 1.95, 12.13, 5.3,
    "vector<int> v(200005, 0);\nvector<int> pre(200005, 0);\n\nvoid solve() {\n  // step1\n  int n, k, q; cin >> n >> k >> q;\n  while(n--) {\n    int a, b; cin >> a >> b;\n    v[a]++;\n    v[b+1]--;\n  }\n  // step2 => prefix sum to diff array and also prefix sum customize to k admissble recipes\n  for(int i = 1; i <= 200000; ++i) {\n    v[i] += v[i - 1];\n    pre[i] = pre[i - 1] + (v[i] >= k? 1 : 0);\n  }\n  // step3 => print the answers according to prefix sum at O(n + m + q)\n  while (q--) {\n    int l, r; cin >> l >> r;\n    cout << pre[r] - pre[l-1] << endl;\n  }\n}", { fill: C.CARD2, size: 12 });
}

D.closing();
const OUT = process.argv[2] || "ICPC-HUE-Session-05-Complexity-Adhoc.pptx";
D.save(OUT).then(() => addAnimations(OUT)).then(() => console.log("animations added"));
