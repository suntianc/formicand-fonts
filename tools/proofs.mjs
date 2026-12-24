// Capture the same files a reviewer can open from a disconnected machine.
import { chromium } from "playwright";
import { resolve } from "node:path";
import { mkdir } from "node:fs/promises";
import { pathToFileURL } from "node:url";

const dir = resolve("dist", "proofs");
await mkdir(dir, { recursive: true });
const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 1320, height: 900 },
    deviceScaleFactor: 1,
    offline: true,
    locale: "zh-CN",
  });
  await page.goto(pathToFileURL(resolve(process.argv[2] ?? "dist/Formicand-Fonts-Lite.html")).href);
  async function record(pageId, name) {
    await page.locator('nav a[href="#' + pageId + '"]').click();
    await page.locator("#" + pageId).waitFor();
    await page.mouse.move(0, 0);
    await page.evaluate(async () => {
      await document.fonts.ready;
      await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
    });
    await page.screenshot({ path: resolve(dir, name + ".png"), fullPage: true, animations: "disabled" });
  }
  await record("sample", "specimen");
  await record("mono", "alignment");
  await record("terminal", "terminal");
  await page.locator("#theme").click();
  await page.locator('nav a[href="#chat"]').click();
  await page.locator("#split").check();
  await record("chat", "comparison");
  await page.locator("#theme").click();
  await record("scripts", "languages");
} finally {
  await browser.close();
}
