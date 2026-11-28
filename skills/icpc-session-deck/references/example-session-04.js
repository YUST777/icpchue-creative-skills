// ICPC HUE — Session 04: Strings & Functions.
// node session-04-strings-functions.js ../../output/pptx/ICPC-HUE-Session-04-Strings-Functions.pptx
const D = require("../scripts/lib")({
  title: "ICPC HUE — Session 04: Strings & Functions",
  sections: ["Start", "Strings", "Functions", "Wrap-up"],
});
const { pres, C, T, MONO, frame, card, code, rows, divider, table, cells, compare } = D;

D.cover({ session: "04", level: "0", lines: ["Strings", "& Functions"], sub: "Text as an array · built-in tools · write your own functions", foot: "Season 2027" });

{
  const s = frame("LIGHT", "Start", "Today", "Today's plan", "Strings first, then functions to reuse the code we write.");
  rows(s, 0.6, 2.75, 7.4, [
    ["Strings", "An array of characters, reading lines with getline"],
    ["String tools", "Built-in functions and joining with +"],
    ["Functions", "Why, syntax, built-in vs your own"],
    ["Passing & returning", "Value vs reference, arrays, vector, overloading"],
  ], false, 1.0);
  card(s, 8.9, 2.75, 3.85, 2.6, C.NAVY);
  s.addText("TODAY'S GOAL", T({ x: 9.2, y: 3.0, w: 3.3, h: 0.3, fontSize: 11, bold: true, charSpacing: 2, color: C.YEL }));
  s.addText("Write a piece of logic once, then call it anywhere.", T({ x: 9.2, y: 3.4, w: 3.3, h: 1.7, fontSize: 19, bold: true, color: C.WHITE, valign: "top" }));
}

divider("Strings", "00", "Strings", "An array of characters");

{
  const s = frame("LIGHT", "Strings", "Connect to arrays", "A string is an array of chars", "Everything you did with arrays works here: index, size, loop.");
  s.addText("s", T({ x: 0.6, y: 2.6, w: 0.6, h: 0.85, fontFace: MONO, fontSize: 28, bold: true, color: C.BLUE, valign: "middle" }));
  cells(s, 1.2, 2.6, ["H", "O", "R", "U", "S"], [["[0]", "[1]", "[2]", "[3]", "[4]"]], { w: 1.1, h: 0.85, hi: 0 });
  s.addText([{ text: "s.size()", options: { fontFace: MONO, bold: true, color: C.INK } }, { text: "  =  5", options: { color: C.MUTED } }], T({ x: 7.0, y: 2.6, w: 3.5, h: 0.85, fontSize: 20, valign: "middle" }));
  code(s, 0.6, 4.15, 7.0, 2.75, "string s = \"HORUS\";\ncout << s[0];             // H\ncout << s.size();         // 5\nfor (int i = 0; i < s.size(); i++)\n    cout << s[i] << ' ';  // H O R U S", { size: 15 });
  rows(s, 8.1, 4.2, 4.65, [
    ["Index", "s[0] is the first char, s.size() - 1 the last"],
    ["One char", "s[i] is a char, in single quotes: 'H'"],
  ], false, 1.2);
}

{
  const s = frame("DARK", "Strings", "Reading input", "cin >> vs getline", "cin >> reads one word. getline reads the whole line.");
  code(s, 0.6, 2.6, 7.2, 4.2,
    "string word;\ncin >> word;          // \"Ahmed\"  (stops at space)\n\nstring line;\ngetline(cin, line);   // \"Ahmed Ali\"\n\nint n;  cin >> n;\n!cin.ignore();         // skip the Enter\ngetline(cin, line);   // the next real line", { fill: C.CARD2, size: 15 });
  rows(s, 8.3, 2.7, 4.45, [
    ["cin >>", "Stops at the first space or Enter"],
    ["getline", "Reads everything until Enter, spaces included"],
    ["cin.ignore()", "Needed between cin >> and getline"],
  ], true, 1.2);
}

{
  const s = frame("LIGHT", "Strings", "Why cin.ignore()?", "The Enter that stays behind", "Input:  3  then  Ahmed Ali");
  const buf = ["3", "\\n", "A", "h", "m", "e", "d", " ", "A", "l", "i", "\\n"];
  s.addText("input", T({ x: 0.6, y: 2.7, w: 1.2, h: 0.8, fontSize: 14, bold: true, color: C.BLUE, valign: "middle" }));
  cells(s, 1.8, 2.7, buf, null, { w: 0.85, h: 0.8, fs: 20, hi: [1] });
  const steps = [
    ["cin >> n", "reads 3, leaves \\n in the input", 0],
    ["getline (no ignore)", "sees \\n first: returns an empty line ✗", 1],
    ["cin.ignore() first", "throws away \\n, so getline gets \"Ahmed Ali\" ✓", 2],
  ];
  steps.forEach(([k, v, i]) => {
    const y = 4.0 + i * 0.85;
    card(s, 0.6, y, 12.13, 0.7, i === 1 ? "FDECEC" : i === 2 ? "E8F6EE" : C.WHITE);
    s.addText(k, T({ x: 0.9, y, w: 3.6, h: 0.7, fontFace: MONO, fontSize: 16, bold: true, color: C.INK, valign: "middle" }));
    s.addText(v, T({ x: 4.6, y, w: 8, h: 0.7, fontSize: 16, color: C.INK, valign: "middle" }));
  });
}

{
  const s = frame("DARK", "Strings", "Built-in", "Built-in string functions", "Every example starts from  s = \"contest\".");
  table(s, 0.6, 2.55, [4.4, 4.6, 3.13], ["Call", "What it does", "Result"], [
    ["s.size()", "Number of characters", "7"],
    ["s.at(2)", "Like s[2], but checks the index", "'n'"],
    ["s.substr(0, 3)", "3 characters from index 0", "con"],
    ["s.find(\"test\")", "First position, or string::npos", "3"],
    ["s.insert(0, \"my \")", "Insert text at a position", "my contest"],
    ["sort(s.begin(), s.end())", "Letters in order", "cenostt"],
    ["reverse(s.begin(), s.end())", "Flips the string", "tsetnoc"],
    ["s.push_back('!')", "Add one char at the end", "contest!"],
    ["s.pop_back()", "Remove the last char", "contes"],
    ["s.erase(1, 3)", "Remove 3 chars from index 1", "cest"],
  ], { mono: [0, 2], rowH: 0.42 });
}

{
  const s = frame("LIGHT", "Strings", "In action", "find + substr together", "Split an email into user and site.");
  s.addText("e", T({ x: 0.6, y: 2.6, w: 0.5, h: 0.75, fontFace: MONO, fontSize: 26, bold: true, color: C.BLUE, valign: "middle" }));
  cells(s, 1.1, 2.6, "ahmed@hue.edu".split(""), [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]], { w: 0.8, h: 0.75, fs: 20, hi: 5 });
  code(s, 0.6, 4.05, 7.4, 2.85, "string e = \"ahmed@hue.edu\";\nint at = e.find('@');          // 5\nstring user = e.substr(0, at);  // ahmed\nstring site = e.substr(at + 1); // hue.edu", { size: 15 });
  rows(s, 8.5, 4.1, 4.25, [
    ["substr(pos, len)", "len chars from pos"],
    ["substr(pos)", "From pos to the end"],
  ], false, 1.2);
}

{
  const s = frame("DARK", "Strings", "Joining", "Join strings with +", "+ makes a new string, += adds to the end of one.");
  code(s, 0.6, 2.6, 7.6, 4.2,
    "string a = \"ICPC\", b = \"HUE\";\nstring c = a + \" \" + b;    // ICPC HUE\nc += \"!\";                   // ICPC HUE!\nstring d = \"Hi \" + a;       // Hi ICPC\n\n!string x = \"Hi \" + \"there\"; // ✗ error", { fill: C.CARD2, size: 15 });
  rows(s, 8.7, 2.7, 4.05, [
    ["+", "Joins two or more strings into a new one"],
    ["+=", "Appends to the same string"],
    ["Rule", "One side must be a string, not two \"texts\""],
  ], true, 1.2);
}

// Live demo: the program from class, split in three. Output is from running it.
function demo(kicker, ttl, sub, src, input, output, dark) {
  const s = frame(dark ? "DARK" : "LIGHT", "Strings", kicker, ttl, sub);
  code(s, 0.6, 2.6, 7.6, 4.3, src, { size: 15, fill: dark ? C.CARD2 : C.CARD });
  let y = 2.6;
  const lab = (t) => s.addText(t, T({ x: 8.6, y, w: 4.1, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: dark ? C.YEL : C.BLUE }));
  if (input) {
    lab("INPUT"); y += 0.35;
    code(s, 8.6, y, 4.13, 1.15, input, { size: 13, fill: dark ? C.CARD2 : C.CARD });
    y += 1.35;
  }
  lab("OUTPUT"); y += 0.35;
  card(s, 8.6, y, 4.13, 6.9 - y, dark ? C.WHITE : C.WHITE);
  s.addText(output.split("\n").map((t, i, a) => ({ text: t, options: { breakLine: i < a.length - 1 } })),
    T({ x: 8.85, y: y + 0.2, w: 3.7, h: 6.9 - y - 0.4, fontFace: MONO, fontSize: 13, bold: true, color: C.INK, valign: "top", lineSpacingMultiple: 1.15 }));
}

demo("Live demo · 1", "Build a profile", "Read a word and a full line, then join them.",
  "string name, university;\ncin >> name;\ncin.ignore();\ngetline(cin, university);\n\nstring profile = name + \" - \" + university;\n!profile += \"!\";\ncout << \"Profile: \" << profile << \"\\n\";",
  "Basel\nHorus University", "Profile: Basel - Horus\nUniversity!", false);

demo("Live demo · 2", "Size, pop, push, find", "Same profile, keep editing it.",
  "cout << \"Length: \" << profile.size();\nprofile.pop_back();       // remove '!'\nprofile.push_back('#');   // add '#'\ncout << profile;\n\nint pos = profile.find(\"Horus\");\ncout << pos;\nif (pos != string::npos) {\n!    string city = profile.substr(pos, 8);\n    cout << \"substr: \" << city;\n}",
  null, "Length: 25\n\nBasel - Horus\nUniversity#\n\n8\n\nsubstr: Horus Un", true);

demo("Live demo · 3", "Email, erase, reverse, sort, insert", "",
  "string email = \"8251351@horus.edu.eg\";\nint at_index = email.find('@');\nstring user = email.substr(0, at_index);\nstring domain = email.substr(at_index + 1);\n\n!profile.erase(name.size(), 3);  // remove \" - \"\n\nstring word = \"icpc2026\";\nreverse(word.begin(), word.end());\nsort(word.begin(), word.end());\n\nstring test = \"basel\";\ntest.insert(1, \"f\");",
  null, "User: 8251351\nDomain: horus.edu.eg\n\nAfter erase:\nBaselHorus University#\n\nReversed: 6202cpci\nSorted:   0226ccip\n\nbfasel", false);

divider("Functions", "01", "Functions", "Write it once, call it anywhere");

compare(frame("LIGHT", "Functions", "Why functions?", "Why do we need functions?", "Check if a and b are prime. Then imagine checking 10 numbers."),
  ["WITHOUT A FUNCTION", C.RED, "Copy, paste, rename. One bug means fixing every copy.", "// is a prime?\nfor (int i = 2; i * i <= a; i++) ...\n// is b prime? copy, paste\nfor (int i = 2; i * i <= b; i++) ...\n// and again for c, d, e ..."],
  ["WITH A FUNCTION", C.GREEN, "Write the logic once. Call it with any number.", "bool isPrime(int x) { ... }\n\ncout << isPrime(a);\ncout << isPrime(b);\ncout << isPrime(c);"]);

{
  const s = frame("DARK", "Functions", "Syntax", "Anatomy of a function", "Four parts. The compiler needs all of them.");
  const parts = [["int", "return type"], ["add", "name"], ["(int a, int b)", "parameters"], ["{ return a + b; }", "body"]];
  let x = 0.6;
  parts.forEach(([t, lab], i) => {
    const w = Math.max(1.4, 0.42 + t.length * 0.2);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.75, w, h: 0.85, fill: { color: i === 0 ? C.YEL : C.CARD2 }, rectRadius: 0.08, line: { color: i === 0 ? C.YEL : "2A3870" } });
    s.addText(t, T({ x, y: 2.75, w, h: 0.85, align: "center", valign: "middle", fontFace: MONO, fontSize: 20, bold: true, color: i === 0 ? C.INK : C.WHITE }));
    s.addText(lab, T({ x, y: 3.7, w, h: 0.35, align: "center", fontSize: 14, bold: true, color: C.YEL }));
    x += w + 0.15;
  });
  code(s, 0.6, 4.4, 6.6, 2.45, "int add(int a, int b) {\n    return a + b;\n}\n\nint s = add(2, 3);   // 5", { fill: C.CARD2, size: 15 });
  rows(s, 7.7, 4.45, 5.05, [
    ["return", "Sends the answer back and ends the function"],
    ["void", "Return type when nothing comes back"],
  ], true, 1.15);
}

{
  const s = frame("LIGHT", "Functions", "Two kinds", "Built-in vs user-defined", "C++ already has many. When it doesn't, you write your own.");
  for (const [x, lab, txt, src] of [
    [0.6, "BUILT-IN", "Ready to use, from bits/stdc++.h.", "max(3, 7)      // 7\nmin(3, 7)      // 3\nabs(-4)        // 4\nsqrt(16)       // 4\npow(2, 10)     // 1024\nswap(a, b);"],
    [6.8, "USER-DEFINED", "Yours. Declare it above main, then call it.", "int square(int x) {\n    return x * x;\n}\n\nint main() {\n    cout << square(5); // 25\n}"],
  ]) {
    card(s, x, 2.6, 5.95, 4.3, C.WHITE);
    s.addText(lab, T({ x: x + 0.3, y: 2.85, w: 5, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.BLUE }));
    s.addText(txt, T({ x: x + 0.3, y: 3.2, w: 5.4, h: 0.4, fontSize: 15, color: C.INK }));
    code(s, x + 0.3, 3.75, 5.35, 2.85, src, { size: 15 });
  }
}

{
  const s = frame("DARK", "Functions", "Passing", "Pass by value vs by reference", "Same call, one character apart: &");
  for (const [x, lab, src, note, boxes] of [
    [0.6, "BY VALUE · A COPY", "void addOne(int x) {\n    x++;\n}\nint a = 5;\naddOne(a);   // a = 5", "x is a copy. Changing it does not touch a.", [["a", "5"], ["x", "6"]]],
    [6.8, "BY REFERENCE · THE SAME BOX", "void addOne(int &x) {\n    x++;\n}\nint a = 5;\n!addOne(a);   // a = 6", "x is another name for a. Changes stick.", [["a = x", "6"]]],
  ]) {
    card(s, x, 2.55, 5.95, 4.4, C.CARD2);
    s.addText(lab, T({ x: x + 0.3, y: 2.75, w: 5.4, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: C.YEL }));
    code(s, x + 0.3, 3.15, 3.35, 2.6, src, { size: 13, fill: C.NAVY });
    boxes.forEach(([n, v], i) => {
      const bx = x + 3.95, by = 3.25 + i * 1.25, bw = boxes.length === 1 ? 1.65 : 1.2;
      s.addShape(pres.shapes.RECTANGLE, { x: bx, y: by, w: bw, h: 0.8, fill: { color: i === 0 && boxes.length === 1 ? C.YEL : C.NAVY }, line: { color: C.YEL, width: 1.25 } });
      s.addText(v, T({ x: bx, y: by, w: bw, h: 0.8, align: "center", valign: "middle", fontFace: MONO, fontSize: 24, bold: true, color: boxes.length === 1 ? C.INK : C.WHITE }));
      s.addText(n, T({ x: bx, y: by + 0.83, w: bw, h: 0.3, align: "center", fontFace: MONO, fontSize: 13, color: C.SOFT }));
    });
    s.addText(note, T({ x: x + 0.3, y: 6.0, w: 5.4, h: 0.7, fontSize: 15, color: C.WHITE, valign: "top" }));
  }
}

{
  const s = frame("LIGHT", "Functions", "Classic example", "Swap needs a reference", "Without &, the function swaps two copies and nothing changes.");
  code(s, 0.6, 2.6, 7.2, 4.2,
    "void mySwap(int &a, int &b) {\n    int t = a;\n    a = b;\n    b = t;\n}\n\nint p = 1, q = 2;\nmySwap(p, q);\n!cout << p << q;    // 21", { size: 16 });
  rows(s, 8.3, 2.7, 4.45, [
    ["Use &", "When the function must change the caller's variable"],
    ["Skip &", "When it only reads the value"],
    ["Built-in", "swap(p, q) already does this"],
  ], false, 1.2);
}

{
  const s = frame("DARK", "Functions", "Arrays", "Passing an array", "The function gets the original array, not a copy.");
  code(s, 0.6, 2.6, 7.6, 4.2,
    "int sum(int a[], int n) {\n    int s = 0;\n    for (int i = 0; i < n; i++) s += a[i];\n    return s;\n}\nvoid fillZero(int a[], int n) {\n!    for (int i = 0; i < n; i++) a[i] = 0;\n}\nint arr[] = {4, 1, 3};\ncout << sum(arr, 3);   // 8\nfillZero(arr, 3);      // arr is now 0 0 0", { fill: C.CARD2, size: 14 });
  rows(s, 8.7, 2.7, 4.05, [
    ["int a[]", "Brackets, no size inside"],
    ["Pass n too", "The function can't know the size"],
    ["No & needed", "Changes inside reach the original"],
  ], true, 1.2);
}

{
  const s = frame("LIGHT", "Functions", "Many answers", "Return many values with vector", "return sends back one thing. Pack several into a vector.");
  code(s, 0.6, 2.6, 7.6, 4.2,
    "vector<int> minMax(int a[], int n) {\n    int mn = a[0], mx = a[0];\n    for (int i = 1; i < n; i++) {\n        mn = min(mn, a[i]);\n        mx = max(mx, a[i]);\n    }\n!    return {mn, mx};\n}\nvector<int> r = minMax(arr, 3);\ncout << r[0] << ' ' << r[1];   // 1 4", { size: 14 });
  rows(s, 8.7, 2.7, 4.05, [
    ["vector<int>", "The return type: a list of ints"],
    ["{mn, mx}", "Builds the vector right in the return"],
    ["r[0], r[1]", "Read the answers like an array"],
  ], false, 1.2);
}

{
  const s = frame("DARK", "Functions", "Overloading", "Same name, different parameters", "The compiler picks the version that matches the call.");
  code(s, 0.6, 2.6, 7.8, 4.2,
    "int add(int a, int b)          { return a + b; }\ndouble add(double a, double b) { return a + b; }\nint add(int a, int b, int c)   { return a + b + c; }\n\nadd(2, 3);       // int version     → 5\nadd(2.5, 1.5);   // double version  → 4\nadd(1, 2, 3);    // three numbers   → 6", { fill: C.CARD2, size: 13 });
  rows(s, 8.9, 2.7, 3.85, [
    ["Allowed", "Different types or count of parameters"],
    ["Picked by", "The arguments you pass"],
    ["Not enough", "Only a different return type: error"],
  ], true, 1.2);
}

{
  const s = frame("LIGHT", "Wrap-up", "Critical traps", "Two traps: forgot & and find fails", "Both give Wrong Answer with no error message.");
  compare(s,
    ["FORGOT &", C.RED, "The function changes a copy, so the caller sees nothing.", "void addOne(int x) { x++; }  // ✗\nvoid addOne(int &x) { x++; } // ✓"],
    ["FIND CAN FAIL", C.RED, "When the text isn't there, find returns string::npos.", "if (s.find(\"x\") != string::npos)\n    cout << \"found\";  // ✓"]);
}

{
  const s = frame("LIGHT", "Wrap-up", "Recap", "What to remember", "Five lines to take home.");
  rows(s, 0.6, 2.6, 12.1, [
    ["Strings", "An array of chars: s[i], s.size(), loop like an array"],
    ["Input", "cin >> for a word, getline for a line, cin.ignore() between them"],
    ["Tools", "substr, find, insert, erase, push_back, pop_back, and + to join"],
    ["Functions", "return type, name, parameters, body. void returns nothing"],
    ["Passing", "& to change the original, arrays always change it, vector for many answers"],
  ], false, 0.85);
}

D.closing();
D.save(process.argv[2] || "deck.pptx");
