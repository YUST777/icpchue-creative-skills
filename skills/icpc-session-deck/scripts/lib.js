// Shared look for ICPC HUE Level 0/1 session decks (Navy / Signal Yellow / Royal Blue).
// Portable: resolves logos & cover/closing backgrounds relative to ../assets by default.
// Usage:
//   const D = require("./lib")({ title: "ICPC HUE — Session 06", sections: ["Start", "Topic", "Wrap-up"] });
//   D.cover({ ... });
//   ...build slides...
//   D.closing();
//   D.save("out.pptx").then(() => addAnimations("out.pptx"));
const pptxgen = require("pptxgenjs");
const path = require("path");

const DEFAULT_ASSETS = path.resolve(__dirname, "../assets");

const C = {
  NAVY: "09122F",
  INK: "0B1533",
  CARD: "0A1430",
  CARD2: "141F4A",
  YEL: "F7C531",
  BLUE: "1D4ED8",
  MUTED: "5B6B85",
  LIGHT: "F6F8FC",
  LINE: "E3E7F0",
  PALE: "EEF1F8",
  CODE: "E6EAF2",
  COMMENT: "7C8BB0",
  WHITE: "FFFFFF",
  SOFT: "AEB8D3",
  RED: "DC2626",
  GREEN: "16A34A",
};

// Courier New ships on every OS; Consolas breaks width calculations on LibreOffice/Linux
const HEAD = "Noto Sans";
const MONO = "Courier New";

module.exports = function deck({ title, sections, assetsDir = DEFAULT_ASSETS }) {
  const A = (p) => path.join(assetsDir, p);
  const LOGO = A("logo-icpc-hue.png");
  const LOGO_AI = A("logo-ai-faculty.png");
  const LOGO_HUE = A("logo-hue-white.png");

  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in (16:9)
  pres.title = title;
  pres.author = "ICPC HUE";
  pres.theme = { headFontFace: HEAD, bodyFontFace: HEAD };

  // LIGHT and DARK slide masters: logo, wordmark, divider rule, slide number, kicker/title/sub placeholders
  for (const [name, bg, word, kick, ttl, sub] of [
    ["LIGHT", C.LIGHT, C.BLUE, C.MUTED, C.INK, C.MUTED],
    ["DARK", C.NAVY, C.WHITE, C.SOFT, C.WHITE, C.SOFT],
  ]) {
    pres.defineSlideMaster({
      title: name,
      background: { color: bg },
      objects: [
        { image: { path: LOGO, x: 0.6, y: 0.3, w: 0.64, h: 0.42 } },
        {
          text: {
            text: "ICPC HUE",
            options: {
              x: 1.32, y: 0.3, w: 1.6, h: 0.42,
              fontFace: HEAD, fontSize: 16, bold: true, color: word, margin: 0, valign: "middle",
            },
          },
        },
        {
          line: {
            x: 0.6, y: 0.88, w: 12.13, h: 0,
            line: { color: name === "LIGHT" ? C.LINE : "1B2652", width: 0.75 },
          },
        },
        {
          placeholder: {
            options: {
              name: "kicker", type: "body", x: 2.9, y: 0.3, w: 6, h: 0.42,
              fontFace: HEAD, fontSize: 11, bold: true, color: kick, charSpacing: 3, margin: 0, valign: "middle",
            },
            text: "",
          },
        },
        {
          placeholder: {
            options: {
              name: "title", type: "title", x: 0.6, y: 1.12, w: 12.1, h: 0.75,
              fontFace: HEAD, fontSize: 36, bold: true, color: ttl, margin: 0, valign: "middle", align: "left",
            },
            text: "",
          },
        },
        {
          placeholder: {
            options: {
              name: "sub", type: "body", x: 0.6, y: 1.88, w: 12.1, h: 0.4,
              fontFace: HEAD, fontSize: 16, color: sub, margin: 0, valign: "middle",
            },
            text: "",
          },
        },
      ],
      slideNumber: {
        x: 12.3, y: 0.3, w: 0.45, h: 0.3,
        fontFace: HEAD, fontSize: 12, bold: true, color: ttl, align: "right",
      },
    });
  }

  pres.defineSlideMaster({ title: "PLAIN", background: { color: C.NAVY }, objects: [] });
  sections.forEach((t) => pres.addSection({ title: t }));

  const T = (o) => Object.assign({ isTextBox: true, margin: 0, fontFace: HEAD }, o);

  function need(section) {
    if (!sections.includes(section)) throw new Error(`Section "${section}" is not in sections: ${JSON.stringify(sections)}. Add it to the sections list at the top.`);
  }

  function frame(master, section, kicker, ttl, sub) {
    need(section);
    const s = pres.addSlide({ masterName: master, sectionTitle: section });
    s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
    s.addText(ttl, { placeholder: "title" });
    if (sub) s.addText(sub, { placeholder: "sub" });
    return s;
  }

  function card(s, x, y, w, h, fill) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x, y, w, h, fill: { color: fill }, rectRadius: 0.12, line: { color: fill },
    });
  }

  // Code card: "//" comments render grey; prefix a line with "!" to highlight it in Signal Yellow.
  function code(s, x, y, w, h, src, o = {}) {
    card(s, x, y, w, h, o.fill || C.CARD);
    const runs = [];
    src.split("\n").forEach((ln, i, all) => {
      let col = C.CODE;
      if (ln.startsWith("!")) {
        ln = ln.slice(1);
        col = C.YEL;
      }
      const k = ln.indexOf("//");
      const parts = k >= 0 ? [[ln.slice(0, k), col], [ln.slice(k), C.COMMENT]] : [[ln || " ", col]];
      parts.forEach(([t, c], j) =>
        runs.push({
          text: t,
          options: { color: c, breakLine: j === parts.length - 1 && i < all.length - 1 },
        })
      );
    });
    s.addText(
      runs,
      T({
        x: x + 0.35, y: y + 0.3, w: w - 0.6, h: h - 0.6,
        fontFace: MONO, fontSize: o.size || 16, valign: "top", lineSpacingMultiple: 1.12,
      })
    );
  }

  // Numbered explanation rows: first badge is yellow, remaining badges subtle navy/pale.
  function rows(s, x, y, w, items, dark, gap = 1.15) {
    items.forEach(([label, text], i) => {
      const yy = y + i * gap;
      const badgeFill = i === 0 ? C.YEL : dark ? C.CARD2 : C.PALE;
      s.addShape(pres.shapes.OVAL, {
        x, y: yy, w: 0.52, h: 0.52, fill: { color: badgeFill }, line: { color: badgeFill },
      });
      s.addText(
        String(i + 1),
        T({
          x, y: yy, w: 0.52, h: 0.52, align: "center", valign: "middle",
          fontSize: 14, bold: true, color: i === 0 ? C.INK : dark ? C.WHITE : C.INK,
        })
      );
      s.addText(
        label.toUpperCase(),
        T({
          x: x + 0.8, y: yy - 0.02, w: w - 0.8, h: 0.28,
          fontSize: 11, bold: true, charSpacing: 2, color: dark ? C.YEL : C.BLUE,
        })
      );
      s.addText(
        text,
        T({
          x: x + 0.8, y: yy + 0.26, w: w - 0.8, h: 0.6,
          fontSize: 16, color: dark ? C.WHITE : C.INK, valign: "top",
        })
      );
      if (i < items.length - 1) {
        s.addShape(pres.shapes.LINE, {
          x: x + 0.8, y: yy + gap - 0.17, w: w - 0.8, h: 0,
          line: { color: dark ? "1B2652" : C.LINE, width: 0.75 },
        });
      }
    });
  }

  function divider(section, num, ttl, sub) {
    need(section);
    const s = pres.addSlide({ masterName: "PLAIN", sectionTitle: section });
    s.addImage({ path: LOGO, x: 0.6, y: 0.3, w: 0.64, h: 0.42 });
    s.addText(num, T({ x: 0.6, y: 2.75, w: 6, h: 1.1, fontSize: 72, bold: true, color: C.YEL }));
    s.addText(ttl, T({ x: 0.6, y: 3.85, w: 10, h: 0.8, fontSize: 40, bold: true, color: C.WHITE }));
    s.addText(sub, T({ x: 0.6, y: 4.7, w: 10, h: 0.45, fontSize: 18, color: C.SOFT }));
  }

  function table(s, x, y, colW, head, body, o = {}) {
    const hd = head.map((t) => ({
      text: t, options: { bold: true, color: C.WHITE, fill: { color: C.NAVY }, fontSize: 14 },
    }));
    const bd = body.map((r) =>
      r.map((t, j) => ({
        text: t,
        options: {
          color: j === 0 ? C.BLUE : C.INK,
          bold: j === 0,
          fontFace: o.mono && o.mono.includes(j) ? MONO : HEAD,
          fontSize: 14,
          fill: { color: C.WHITE },
        },
      }))
    );
    s.addTable([hd, ...bd], {
      x, y, colW, fontFace: HEAD, rowH: o.rowH || 0.44, valign: "middle",
      margin: [0, 0.12, 0, 0.12], border: { type: "solid", pt: 0.75, color: C.LINE },
    });
  }

  // Row of array/memory cells: values inside boxes, optional index rows underneath.
  function cells(s, x, y, vals, labels, o = {}) {
    const w = o.w || 1.0;
    const h = o.h || 0.9;
    vals.forEach((v, i) => {
      const hi = Array.isArray(o.hi) ? o.hi.includes(i) : o.hi === i;
      s.addShape(pres.shapes.RECTANGLE, {
        x: x + i * w, y, w, h,
        fill: { color: hi ? C.YEL : o.dark ? C.CARD2 : C.WHITE },
        line: { color: o.dark ? "2A3870" : "C9D1E3", width: 1 },
      });
      s.addText(
        String(v),
        T({
          x: x + i * w, y, w, h, align: "center", valign: "middle",
          fontFace: MONO, fontSize: o.fs || 24, bold: true,
          color: hi ? C.INK : o.dark ? C.WHITE : C.INK,
        })
      );
      (labels || []).forEach((lab, k) =>
        s.addText(
          String(lab[i]),
          T({
            x: x + i * w, y: y + h + 0.08 + k * 0.32, w, h: 0.3,
            align: "center", fontFace: MONO, fontSize: 12,
            color: k === 0 ? (o.dark ? C.YEL : C.BLUE) : o.dark ? C.SOFT : C.MUTED,
          })
        )
      );
    });
  }

  // Two side-by-side white comparison cards (e.g., Bad vs Good, Without vs With).
  function compare(s, left, right, o = {}) {
    for (const [x, [lab, col, txt, src]] of [[0.6, left], [6.8, right]]) {
      card(s, x, 2.6, 5.95, 4.3, C.WHITE);
      s.addText(lab, T({ x: x + 0.3, y: 2.85, w: 5, h: 0.3, fontSize: 12, bold: true, charSpacing: 2, color: col }));
      s.addText(txt, T({ x: x + 0.3, y: 3.2, w: 5.4, h: 0.65, fontSize: 15, color: C.INK, valign: "top" }));
      code(s, x + 0.3, 4.0, 5.35, 2.6, src, { size: o.size || 14 });
    }
  }

  function cover({ session, level, lines, sub, foot = "Season 2027", size = 60, bg = A("cover_bg.jpg") }) {
    const s = pres.addSlide({ masterName: "PLAIN", sectionTitle: sections[0] });
    s.background = { path: bg };
    s.addImage({ path: LOGO, x: 0.6, y: 0.5, w: 1.0, h: 0.66 });
    s.addText("ICPC HUE", T({ x: 1.75, y: 0.5, w: 3, h: 0.66, fontSize: 24, bold: true, color: C.YEL, valign: "middle" }));
    s.addImage({ path: LOGO_AI, x: 10.35, y: 0.5, w: 0.68, h: 0.66 });
    s.addImage({ path: LOGO_HUE, x: 11.15, y: 0.55, w: 1.6, h: 0.58 });
    const chip = `SESSION ${session}  ·  LEVEL ${level}`;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: 0.6, y: 2.43, w: 2.6, h: 0.4, fill: { color: C.YEL }, rectRadius: 0.2, line: { color: C.YEL },
    });
    s.addText(chip, T({ x: 0.6, y: 2.43, w: 2.6, h: 0.4, align: "center", valign: "middle", fontSize: 12, bold: true, charSpacing: 2, color: C.INK }));
    s.addText(lines.join("\n"), T({ x: 0.6, y: 3.0, w: 8, h: 1.0 * lines.length, fontSize: size, bold: true, color: C.WHITE, valign: "top", lineSpacingMultiple: 0.95 }));
    s.addText(sub, T({ x: 0.6, y: 3.0 + lines.length * 1.0 + 0.15, w: 9.5, h: 0.45, fontSize: 20, color: "C9D1E8" }));
    s.addText(foot, T({ x: 0.6, y: 6.75, w: 5, h: 0.35, fontSize: 14, color: C.SOFT }));
  }

  function closing(bg = A("closing.jpg")) {
    const s = pres.addSlide({ masterName: "PLAIN", sectionTitle: sections[sections.length - 1] });
    s.background = { path: bg };
  }

  return {
    pres, C, T, MONO, LOGO, LOGO_AI, LOGO_HUE,
    frame, card, code, rows, divider, table, cells, compare, cover, closing,
    save: (out) => {
      require("fs").mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
      return pres.writeFile({ fileName: out }).then(() => console.log("wrote", out));
    },
  };
};
