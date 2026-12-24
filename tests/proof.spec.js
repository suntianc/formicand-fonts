import { expect, test } from "@playwright/test";
import { pathToFileURL } from "node:url";
import { readdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

const local = (rel) => pathToFileURL(resolve("dist", rel)).href;
const faces = ["Sans", "Text", "Mono"];
const samples = JSON.parse(readFileSync("specimen/languages.json", "utf8"));
async function settle(p) {
  await p.evaluate(async () => {
    await new Promise((r) => requestAnimationFrame(r));
    await document.fonts.ready;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  });
}
async function go(p, section) {
  await p.locator('nav a[href="#' + section + '"]').click();
  await expect(p.locator("html")).toHaveAttribute("data-page", section);
  await settle(p);
}
function issues(p) {
  const found = [];
  p.on("request", (r) => {
    if (/^https?:/.test(r.url())) found.push(r.url().slice(0, 120));
  });
  p.on("console", (m) => {
    if (["warning", "error"].includes(m.type())) found.push(m.text().slice(0, 260));
  });
  p.on("pageerror", (e) => found.push(e.message.slice(0, 200)));
  return found;
}

test("portable file works without installation, adjacent resources or network", async ({ page }) => {
  const errors = issues(page);
  const files = [];
  page.on("request", (r) => {
    if (r.url().startsWith("file:")) files.push(r.url());
  });
  await page.goto(local("Formicand-Fonts.html"));
  await settle(page);
  await expect(page.locator("#drawing path.outline")).toHaveCount(1);
  const glyph = page.locator("#glyphs button").filter({ hasText: "中" });
  await glyph.click();
  await expect(page.locator("#width")).toContainText("1000");
  await page.locator("button[data-face=Sans]").click();
  await expect(page.locator("#width")).toContainText("960");
  await page.locator("#outline").click();
  await expect(page.locator("#drawing .point")).toHaveCount(0);
  const input = page.locator("#input");
  await input.fill("雪直 0OI1l 한국어 القراءة");
  await page.locator("#input-region").selectOption("JP");
  await expect(input).toHaveAttribute("lang", "ja");
  await page.locator("#theme").click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.locator("#weight").selectOption("600");
  await expect(page.locator("#weight-en")).toHaveText("SEMIBOLD");
  await page.locator("#size").press("ArrowRight");
  await expect(input).toHaveCSS("font-size", "19px");
  await go(page, "chat");
  await page.locator("#split").check();
  await expect(page.locator("#before")).toBeVisible();
  await expect(page.locator("#after .summary")).toHaveCSS("font-family", /Formicand Text/);
  await page.locator("#plain").uncheck();
  await expect(page.locator("#after .summary")).toHaveCSS("font-family", /Formicand Mono/);
  await go(page, "mono");
  await expect(page.locator("#width-badge")).toContainText("五行等宽");
  await go(page, "scripts");
  await page.locator("#lang-filter [data-tier=B]").click();
  await expect(page.locator("#world>div:visible")).toHaveCount(5);
  await expect(page.locator("#world p[lang=ar]")).toHaveCSS("direction", "rtl");
  await go(page, "sample");
  await expect(input).toHaveValue("雪直 0OI1l 한국어 القراءة");
  await page.locator("#about").click();
  await expect(page.locator("dialog")).toContainText("SIL OPEN FONT LICENSE");
  await page.keyboard.press("Escape");
  await expect(page.locator("dialog")).toBeHidden();
  expect(errors).toEqual([]);
  expect(files).toEqual([local("Formicand-Fonts.html")]);
});

test("Chromium OpenType sanitizer accepts every installed and web face", async ({ page }) => {
  const errors = issues(page);
  await page.goto(local("index.html"));
  const desktop = readdirSync("dist/desktop", { recursive: true }).filter((n) => n.endsWith(".ttf"));
  expect(desktop).toHaveLength(60);
  const failures = await page.evaluate(
    async (urls) => {
      const errors = [];
      for (const font of document.fonts) {
        try {
          await font.load();
        } catch (e) {
          errors.push([font.family, e.message]);
        }
      }
      for (const [i, url] of urls.entries()) {
        const ff = new FontFace("CheckFont" + i, 'url("' + url + '")');
        try {
          await ff.load();
        } catch (e) {
          errors.push([url, e.message]);
        }
      }
      return errors;
    },
    desktop.map((n) => local("desktop/" + n)),
  );
  expect(failures).toEqual([]);
  expect(errors).toEqual([]);
});

for (const proof of ["index.html", "Formicand-Fonts-Lite.html"]) {
  test(
    proof + " uses supplied glyphs for all 20 language lines across families and weights",
    async ({ page }) => {
      const client = await page.context().newCDPSession(page);
      await client.send("DOM.enable");
      await client.send("CSS.enable");
      await page.goto(local(proof));
      await go(page, "scripts");
      const { root } = await client.send("DOM.getDocument");
      const { nodeIds } = await client.send("DOM.querySelectorAll", {
        nodeId: root.nodeId,
        selector: "#world p",
      });
      expect(nodeIds.length).toBe(20);
      for (const face of faces) {
        await page.locator("button[data-face=" + face + "]").click();
        for (const weight of ["400", "600"]) {
          await page.locator("#weight").selectOption(weight);
          await settle(page);
          for (const [i, nodeId] of nodeIds.entries()) {
            const [tier, language, , script] = samples[i];
            const { fonts } = await client.send("CSS.getPlatformFontsForNode", { nodeId });
            const names = fonts.map((f) => f.postScriptName).join("/");
            expect(fonts.length, language).toBeGreaterThan(0);
            expect(
              fonts.every((f) => f.isCustomFont),
              language + " " + names,
            ).toBe(true);
            if (tier === "B") expect(names).toContain("NotoSans" + script);
            else if (script === "Latin") expect(names).toContain("Formicand" + face);
            else if (script === "KR" && face === "Mono") expect(names).toContain("FormicandGrid");
            else
              expect(names).toContain(
                (face === "Sans" && tier === "S" ? "FormicandUI" : "FormicandHan") + script,
              );
          }
        }
      }
    },
  );
}

test("lightweight copy keeps test characters and flags external fallbacks", async ({ page }) => {
  const errors = issues(page);
  await page.goto(local("Formicand-Fonts-Lite.html"));
  await settle(page);
  await expect(page.locator("#input-hint")).toBeEmpty();
  await page.locator("#input").fill("时间 07:20  /  中文字");
  await expect(page.locator("#input-hint")).toBeEmpty();
  await page.locator("#input").fill("Formicand 🐜");
  await expect(page.locator("#input-hint")).toHaveText("含包外字符");
  await page.locator("[data-action=reset-text]").click();
  await expect(page.locator("#input-hint")).toBeEmpty();
  await go(page, "chat");
  await page.locator("#split").check();
  await go(page, "mono");
  await expect(page.locator("#width-badge")).toContainText("五行等宽");
  await go(page, "scripts");
  expect(errors).toEqual([]);
});

test("inline circles stay on the selected web face at both weights", async ({ page }) => {
  const client = await page.context().newCDPSession(page);
  await client.send("DOM.enable");
  await client.send("CSS.enable");
  await page.goto(local("Formicand-Fonts-Lite.html"));
  await go(page, "chat");
  const text = "⓪①②⑨⑩⑪⑳Ⓐⓐ❶❿⓫⓴⓵⓾➀➓⊕⊖⊗⊘⊙◯◯";
  const wide = "㉑㉟㊱㊿㊀㊉";
  await page.locator("#after .reply").evaluate((article, text) => {
    const run = document.createElement("span");
    run.id = "circle-proof";
    run.textContent = text;
    run.style.whiteSpace = "nowrap";
    article.prepend(run);
  }, text + wide);
  const { root } = await client.send("DOM.getDocument");
  const { nodeId } = await client.send("DOM.querySelector", {
    nodeId: root.nodeId,
    selector: "#circle-proof",
  });
  for (const face of faces) {
    await page.locator("button[data-face=" + face + "]").click();
    const region = face === "Sans" ? "UISC" : "HanSC";
    for (const [weight, style] of [
      ["400", "Regular"],
      ["600", "SemiBold"],
    ]) {
      await page.locator("#weight").selectOption(weight);
      await settle(page);
      const { fonts } = await client.send("CSS.getPlatformFontsForNode", { nodeId });
      const hits = Object.fromEntries(fonts.map((f) => [f.postScriptName, f.glyphCount]));
      expect(hits).toEqual({
        [`Formicand${face}-${style}`]: text.length,
        [`Formicand${region}-${style}`]: wide.length,
      });
      const em = await page.locator("#circle-proof").evaluate(
        (el) => el.getBoundingClientRect().width / parseFloat(getComputedStyle(el).fontSize),
      );
      expect(em).toBe(text.length * (face === "Mono" ? 0.5 : 1) + wide.length);
    }
  }
});

for (const scale of [1, 1.25, 1.5, 1.75, 2]) {
  test("alignment at " + scale * 100 + "% simulated density", async ({ browser }) => {
    const page = await browser.newPage({
      offline: true,
      deviceScaleFactor: scale,
      viewport: { width: 1190, height: 890 },
    });
    try {
      const errors = issues(page);
      await page.goto(local("index.html"));
      await go(page, "mono");
      for (const weight of ["400", "600"]) {
        await page.locator("#weight").selectOption(weight);
        await settle(page);
        const widths = await page
          .locator(".pattern span")
          .evaluateAll((items) => items.map((item) => item.getBoundingClientRect().width));
        expect(new Set(widths).size).toBe(1);
        expect(widths[0]).toBe(216);
        await page.locator("#theme").click();
      }
      for (const face of ["Text", "Sans"]) {
        await page.locator("button[data-face=" + face + "]").click();
        await settle(page);
        await expect(page.locator("#width-badge")).toContainText("比例字宽");
        const w = await page
          .locator(".pattern span")
          .evaluateAll((items) => items.map((item) => item.getBoundingClientRect().width));
        expect(w[3]).toBeLessThan(w[4]);
      }
      expect(errors).toEqual([]);
    } finally {
      await page.close();
    }
  });
}

test("the terminal proof uses embedded icons and changes shaping without editing text", async ({
  page,
}) => {
  const errors = issues(page);
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("DOM.enable");
  await cdp.send("CSS.enable");
  await page.goto(local("Formicand-Fonts-Lite.html") + "#terminal");
  await settle(page);
  const { root } = await cdp.send("DOM.getDocument");
  const { nodeId } = await cdp.send("DOM.querySelector", {
    nodeId: root.nodeId,
    selector: ".powerline",
  });
  const code = page.locator("#terminal-input");
  const example = await code.inputValue();
  const sample = "a -> b => x !== y && i >= 1; // 中文";
  await code.fill(sample);
  await code.blur();
  for (const weight of ["400", "600"]) {
    await page.locator("#weight").selectOption(weight);
    await settle(page);
    const { fonts } = await cdp.send("CSS.getPlatformFontsForNode", { nodeId });
    expect(fonts.map((f) => f.postScriptName)).toEqual([
      "FormicandMonoNF-" + (weight === "400" ? "Regular" : "SemiBold"),
    ]);
    expect(fonts[0].isCustomFont).toBe(true);
    for (const family of ["Mono NF", "Mono Code"]) {
      await page.locator('[data-terminal="' + family + '"]').click();
      await settle(page);
      await expect(code).toHaveCSS("font-family", new RegExp("Formicand " + family));
      const connected = await code.screenshot();
      await page.locator("#ligatures").uncheck();
      await settle(page);
      expect((await code.screenshot()).equals(connected)).toBe(false);
      await expect(code).toHaveValue(sample);
      await page.locator("#ligatures").check();
    }
    await page.locator('[data-terminal="Mono NF"]').click();
  }
  await page.locator('[data-terminal="Mono"]').click();
  await expect(page.locator("#ligatures")).toBeDisabled();
  await expect(page.locator(".powerline")).toBeHidden();
  await page.locator("#reset-code").click();
  await expect(code).toHaveValue(example);
  await go(page, "sample");
  await expect(page.locator("button[data-face=Text]")).toBeVisible();
  expect(errors).toEqual([]);
});

test("responsive views fit portable and desktop widths", async ({ page }) => {
  await page.goto(local("index.html"));
  for (const width of [320, 390, 680, 960, 1440]) {
    await page.setViewportSize({ width, height: 860 });
    for (const key of ["sample", "chat", "mono", "terminal", "scripts"]) {
      await go(page, key);
      if (key === "mono") {
        await page.locator("button[data-face=Text]").click();
        await settle(page);
        const gap = await page
          .locator(".sixline")
          .last()
          .evaluate(
            (el) =>
              el.querySelector("output").getBoundingClientRect().right -
              el.querySelector(".pattern span").getBoundingClientRect().right,
          );
        expect(gap).toBeGreaterThan(58);
      }
      const { extra, inside } = await page.evaluate(() => {
        const svg = document.querySelector("#drawing path.outline")?.getBoundingClientRect();
        const footer = document.querySelector(".workspace-foot").getBoundingClientRect();
        // A stable scrollbar gutter is included in root.clientWidth on some
        // platforms. Measure the actual layout area so even small overflows fail.
        const root = document.documentElement;
        return {
          extra: root.scrollWidth - root.getBoundingClientRect().width,
          inside: document.querySelector("#sample").hidden || svg.bottom <= footer.top + 1,
        };
      });
      expect(extra, width + " / " + key).toBe(0);
      expect(inside, width + " / " + key).toBe(true);
    }
  }
});
