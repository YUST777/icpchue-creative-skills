// Click-by-click fade-in for pptxgenjs decks.
// In a slide: anim(s) once, then set s.step = 1, 2, ... before adding shapes;
// shapes added while s.step is N appear together on click N. s.step = 0 = always visible.
// After writeFile: await addAnimations(file) writes <p:timing> into each slide.
const JSZip = require("jszip");
const fs = require("fs");

function anim(s) {
  s.step = 0;
  let k = 0;
  for (const fn of ["addText", "addShape", "addImage"]) {
    const orig = s[fn].bind(s);
    s[fn] = (a, o) => {
      if (s.step && !(o && o.placeholder)) o = Object.assign({}, o, { objectName: `anim${s.step}_${k++}` });
      return orig(a, o);
    };
  }
  return s;
}

async function addAnimations(file) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let xml = await zip.file(name).async("string");
    const groups = {};
    const isSp = {};
    for (const m of xml.matchAll(/<p:(sp|pic)>\s*<p:nv\w+Pr>\s*<p:cNvPr id="(\d+)" name="anim(\d+)_\d+"/g)) {
      (groups[m[3]] = groups[m[3]] || []).push(m[2]);
      isSp[m[2]] = m[1] === "sp";
    }
    const steps = Object.keys(groups).map(Number).sort((a, b) => a - b);
    if (!steps.length) continue;
    let id = 3;
    const clicks = steps.map((st) => {
      const effects = groups[st].map((spid, j) => `<p:par><p:cTn id="${id++}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="${j ? "withEffect" : "clickEffect"}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="${id++}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set><p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="${id++}" dur="400"/><p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>`).join("");
      const outer = id++, inner = id++;
      return `<p:par><p:cTn id="${outer}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${inner}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${effects}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
    }).join("");
    const bld = steps.flatMap((st) => groups[st]).filter((x) => isSp[x]).map((x) => `<p:bldP spid="${x}" grpId="0"/>`).join("");
    const timing = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${clicks}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>${bld ? `<p:bldLst>${bld}</p:bldLst>` : ""}</p:timing>`;
    xml = xml.replace(/<p:timing>[\s\S]*?<\/p:timing>/, "");
    xml = xml.includes("<p:extLst>") && xml.lastIndexOf("<p:extLst>") > xml.indexOf("</p:clrMapOvr>")
      ? xml.replace(/(<\/p:clrMapOvr>)/, `$1${timing}`)
      : xml.replace("</p:sld>", `${timing}</p:sld>`);
    zip.file(name, xml);
  }
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n]; // folder entries break cloud viewers
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

module.exports = { anim, addAnimations };
