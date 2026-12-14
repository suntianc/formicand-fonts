import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  workers: 2,
  timeout: 90000,
  reporter: "list",
  use: { browserName: "chromium", viewport: { width: 1366, height: 900 }, locale: "zh-CN", offline: true },
});
