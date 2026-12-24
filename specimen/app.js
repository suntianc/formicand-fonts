"use strict";
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const root = document.documentElement;
const { shapes, choices, samples, licenses } = specimenData;
const presets = {
  Sans: [16, 1.6, "Interface"],
  Text: [18, 1.75, "Reading"],
  Mono: [16, 1.65, "Monospaced"],
};
let glyph = "2";
const change = (el, prop, val) => el.style.setProperty(prop, val);
const text = (node, value) => {
  node.textContent = value;
};
function make(tag, parent, content, cls) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  if (content !== null) text(el, content);
  parent.append(el);
  return el;
}
function press(button, state) {
  button.setAttribute("aria-pressed", String(state));
}
function plot() {
  const face = shapes[root.dataset.face + $("#weight").value];
  const { path, contours, width, box } = face[glyph];
  const draw = $("#drawing");
  const contour = $("#outline").getAttribute("aria-pressed") === "true";
  const scale = Math.min(272 / Math.max(890, box[3] - box[1]), 328 / width);
  const x0 = 220 - (width * scale) / 2;
  const y0 = 162 + ((box[1] + box[3]) * scale) / 2;
  const X = (x) => x0 + scale * x,
    Y = (y) => y0 - scale * y;
  const guide = (a, b, c, d) => '<path class="guide" d="M' + a + " " + b + "L" + c + " " + d + '"/>';
  let svg = "";
  const cap = glyph.charCodeAt(0) > 0x3000 ? box[3] : face.F.box[3];
  for (const y of [cap, 0]) {
    svg += guide(34, Y(y), 406, Y(y));
    svg += '<text x="26" text-anchor="end" y="' + (Y(y) + 3.5) + '">' + y + "</text>";
  }
  for (const x of [0, width]) svg += guide(X(x), 9, X(x), 313);
  svg +=
    '<path transform="translate(' +
    x0 +
    " " +
    y0 +
    ") scale(" +
    scale +
    " -" +
    scale +
    ')" ' +
    (contour ? 'class="outline"' : 'fill="currentColor"') +
    ' d="' +
    path +
    '"/>';
  if (contour)
    for (const points of contours) {
      for (const [i, [x, y, on]] of points.entries()) {
        if (on) continue;
        const [ax, ay] = points[(i + points.length - 1) % points.length],
          [bx, by] = points[(i + 1) % points.length];
        svg +=
          '<path class="control" d="M' +
          X(ax) +
          " " +
          Y(ay) +
          " L" +
          X(x) +
          " " +
          Y(y) +
          " " +
          X(bx) +
          " " +
          Y(by) +
          '"/>';
      }
      for (const [x, y, on] of points)
        svg += on
          ? '<rect class="point" x="' +
            (X(x) - 2.9) +
            '" y="' +
            (Y(y) - 2.9) +
            '" width="5.8" height="5.8" rx=".8"/>'
          : '<circle cx="' + X(x) + '" cy="' + Y(y) + '" r="2.5" fill="var(--orange)"/>';
    }
  // Only the closed list of build-time glyph paths and numeric coordinates enters the SVG.
  draw.innerHTML = svg;
  draw.setAttribute("aria-label", glyph + " 的字形，字宽 " + width);
  text($("#width"), "字宽 " + width + "  ·  UPM 1000");
  text($("#uni"), "U+" + glyph.codePointAt(0).toString(16).toUpperCase().padStart(4, "0"));
  $$("#glyphs button").forEach((btn) => press(btn, btn.textContent === glyph));
}
for (const ch of choices) {
  const b = make("button", $("#glyphs"), ch);
  b.onclick = () => {
    glyph = ch;
    plot();
  };
}
for (const [btn, d] of [
  ["prev", -1],
  ["next", 1],
]) {
  $("#" + btn).onclick = () => {
    glyph = choices[(choices.indexOf(glyph) + d + choices.length) % choices.length];
    plot();
  };
}
$("#outline").onclick = (e) => {
  press(e.currentTarget, e.currentTarget.getAttribute("aria-pressed") !== "true");
  plot();
};

function scriptFont(script) {
  if (script === "Latin") return "var(--reading)";
  if (["SC", "TC", "JP", "KR", "HK"].includes(script)) {
    return "var(--latin),var(--" + script.toLowerCase() + "),sans-serif";
  }
  return '"Native ' + script + '", var(--reading)';
}
for (const region of ["SC", "TC", "HK", "JP", "KR"]) {
  const [, , lang] = samples.find((t) => t[3] === region);
  const card = make("div", $("#variants"), null);
  make("small", card, lang);
  const p = make("p", card, "雪直", "proof");
  p.lang = lang;
  p.style.fontFamily = scriptFont(region);
}
for (const [tier, title, lang, script, sample] of samples) {
  const row = make("div", $("#world"), null, "language-line");
  row.dataset.tier = tier;
  make("span", row, tier, "tier " + tier.toLowerCase());
  const name = make("div", row, title);
  const line = make("p", row, sample, "proof");
  for (const part of [name, line]) {
    part.lang = lang;
    part.dir = ["he", "ar"].includes(lang) ? "rtl" : "ltr";
    part.style.fontFamily = scriptFont(script);
  }
  make("small", row, (tier === "B" ? "Noto " : "") + script);
}
for (const b of $$("#lang-filter button"))
  b.onclick = () => {
    for (const row of $$(".language-line"))
      row.hidden = b.dataset.tier !== "all" && row.dataset.tier !== b.dataset.tier;
    for (const v of $$("#lang-filter button")) press(v, b === v);
    $("#variants").hidden = b.dataset.tier === "B";
  };
for (const [name, license] of licenses) {
  const d = make("details", $("#credits"), null);
  make("summary", d, name);
  make("pre", d, license);
}
$("#licenses").onclick = $("#about").onclick = () => $("#details").showModal();

for (const el of [$("#before"), $("#after")]) el.append($("#conversation").content.cloneNode(true));
$("#split").onchange = () => {
  $("#before").hidden = !$("#split").checked;
};
$("#plain").onchange = () => $("#after").classList.toggle("plain", $("#plain").checked);
$("#plain").onchange();
for (const b of $$("[data-copy]"))
  b.onclick = async () => {
    const pre = b.parentNode.nextElementSibling;
    try {
      await navigator.clipboard.writeText(pre.innerText);
      text(b, "已复制");
    } catch {
      const r = document.createRange();
      r.selectNodeContents(pre);
      const sel = getSelection();
      sel.removeAllRanges();
      sel.addRange(r);
      text(b, "已选中");
    }
    setTimeout(() => text(b, "复制"), 1800);
  };

const masks = Object.fromEntries(
  Object.entries(specimenData.coverage || {}).map(([name, value]) => [name, atob(value)]),
);
function inputHint() {
  if (!masks.shared) return;
  const masksForFace = [masks[root.dataset.face], masks.shared];
  let missing = false;
  for (const ch of $("#input").value) {
    const code = ch.codePointAt(0);
    if (code < 32 || code === 0x200d || code === 0xfe0f) continue;
    if (!masksForFace.some((m) => m.charCodeAt(code >> 3) & (1 << (code % 8)))) {
      missing = true;
      break;
    }
  }
  text($("#input-hint"), missing ? "含包外字符" : "");
}
$("#input").oninput = inputHint;
const regionPicker = $("#input-region");
function inputFont() {
  const region = regionPicker.value;
  const fallback = ["SC", "TC", "HK", "JP", "KR"].filter((k) => k !== region);
  const stacks = [region, ...fallback].map((k) => "var(--" + k.toLowerCase() + ")");
  const faces = [
    "var(--latin)",
    ...stacks,
    '"Native Arabic"',
    '"Native Hebrew"',
    '"Native Thai"',
    '"Native Devanagari"',
    '"Native Bengali"',
    "sans-serif",
  ];
  $("#input").lang = samples.find((sample) => sample[3] === region)[2];
  $("#input").style.fontFamily = faces.join(",");
  inputHint();
}
regionPicker.onchange = inputFont;
inputFont();
const ticks = make("div", $(".ruler"), null, "ticks");
ticks.style.gridColumn = "2";
for (let i = 1; i <= 6; i++) make("span", ticks, String(i));
for (const [title, value] of [
  ["半角", "ABC123"],
  ["汉字", "中文字"],
  ["全角", "１２３"],
  ["窄字", "iiiiii"],
  ["宽字", "WWWWWW"],
]) {
  const row = make("div", $(".lines"), null, "sixline");
  make("span", row, title);
  make("span", make("div", row, null, "pattern"), value);
  make("output", row, "");
}
function measure() {
  if ($("#mono").hidden) return;
  const width = $(".calibrator").clientWidth;
  const reserve = width >= 640 ? 130 : 75;
  const size = Math.floor(Math.min((width - reserve - 48) / 6.25, Number($("#size").value) * 4.5));
  const offset = Math.min((width - size * 3) / 2, width - reserve - size * 6.25);
  change(root, "--offset", offset + "px");
  change(root, "--ruler-size", size + "px");
  change(root, "--measure-width", size * 3 + "px");
  const readings = $$(".pattern span").map((el) => el.getBoundingClientRect().width);
  $$(".sixline output").forEach((el, i) => text(el, Number(readings[i].toFixed(2)) + " px"));
  const match = Math.max(...readings) - Math.min(...readings) < 0.06;
  text(
    $("#width-badge"),
    match ? "五行等宽 · 每格 " + Number((size / 2).toFixed(2)) + " px" : "比例字宽 · 字母宽度随字形变化",
  );
}
$("#digits").onchange = () => $(".figures").classList.toggle("tabular", $("#digits").checked);
$("#digits").onchange();
window.addEventListener("resize", measure);
document.fonts.addEventListener("loadingdone", measure);

function refresh() {
  const face = root.dataset.face;
  const w = $("#weight").value;
  change(root, "--size", $("#size").value + "px");
  change(root, "--leading", $("#line").value);
  change(root, "--weight", w);
  for (const el of $$(".slider input")) {
    change(el, "--fill", (100 * (el.value - el.min)) / (el.max - el.min) + "%");
    text(el.nextElementSibling, el.id === "size" ? el.value + " px" : Number(el.value).toFixed(2));
  }
  text($("#weight-en"), w === "400" ? "REGULAR" : "SEMIBOLD");
  text($("#family"), face);
  text($("#optical"), presets[face][2].toUpperCase());
  $$(".current-name").forEach((el) => text(el, "Formicand " + face));
  $$(".current-size").forEach((el) =>
    text(el, $("#size").value + " px  /  " + Number($("#line").value).toFixed(2)),
  );
  $$("button[data-face]").forEach((btn) => press(btn, btn.dataset.face === face));
  plot();
  inputHint();
  requestAnimationFrame(measure);
}
function preset(face) {
  root.dataset.face = face;
  $("#size").value = root.dataset.page === "chat" && face === "Text" ? 16 : presets[face][0];
  $("#line").value = presets[face][1];
  $("#weight").value = "400";
  refresh();
}
for (const btn of $$("button[data-face]"))
  btn.onclick = () => {
    root.dataset.face = btn.dataset.face;
    refresh();
  };
for (const selector of ["#size", "#line", "#weight"]) $(selector).oninput = refresh;
function terminalFace(face) {
  const nf = face === "Mono NF";
  const original = face === "Mono";
  const panel = $("#terminal");
  panel.style.setProperty("--terminal-font", '"Formicand ' + face + '"');
  panel.classList.toggle("with-icons", nf);
  text($("#terminal-name"), "Formicand " + face);
  text($("#prompt-name"), nf ? "Oh My Zsh · Powerlevel10k" : "Zsh");
  text($("#chevron"), original ? "$" : "❯");
  for (const b of $$("[data-terminal]")) press(b, b.dataset.terminal === face);
  $("#ligatures").disabled = original;
  $("#ligatures").checked = !original;
  $("#ligatures").onchange();
}
$("#ligatures").onchange = () => {
  $("#terminal").classList.toggle("with-ligatures", $("#ligatures").checked);
};
for (const b of $$("[data-terminal]")) b.onclick = () => terminalFace(b.dataset.terminal);
$("#reset-code").onclick = () => {
  const input = $("#terminal-input");
  input.value = input.defaultValue;
  input.focus();
};
$("#refresh").onclick = () => {
  preset(root.dataset.face);
  if (root.dataset.page === "terminal") terminalFace("Mono NF");
};
$("[data-action=reset-text]").onclick = () => {
  $("#input").value = $("#input").defaultValue;
  regionPicker.value = "SC";
  inputFont();
  $("#input").focus();
};
function theme(value) {
  root.dataset.theme = value;
  $("#theme use").setAttribute("href", value === "dark" ? "#sun" : "#moon");
  $("#theme").setAttribute("aria-pressed", value === "dark" ? "true" : "false");
}
$("#theme").onclick = () => theme(root.dataset.theme === "light" ? "dark" : "light");
function openPage() {
  const page = ["sample", "mono", "chat", "terminal", "scripts"].includes(location.hash.slice(1))
    ? location.hash.slice(1)
    : "sample";
  root.dataset.page = page;
  for (const section of $$(".pane")) section.hidden = section.id !== page;
  for (const a of $$("nav a")) {
    if (a.hash === "#" + page) {
      a.setAttribute("aria-current", "page");
      document.title = "Formicand Fonts · " + a.textContent;
    } else a.removeAttribute("aria-current");
  }
  const terminal = page === "terminal";
  $("#base-faces").hidden = terminal;
  $("#terminal-faces").hidden = !terminal;
  if (terminal) terminalFace("Mono NF");
  preset(page === "mono" || terminal ? "Mono" : "Text");
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", openPage);
theme("light");
openPage();
