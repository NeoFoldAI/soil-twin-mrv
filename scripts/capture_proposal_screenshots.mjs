import playwright from "../frontend/node_modules/playwright/index.js";
import fs from "node:fs/promises";
import path from "node:path";

const ROOT = path.resolve(new URL("..", import.meta.url).pathname);
const OUT = path.join(ROOT, "docs", "screenshots", "proposal");
const BASE_URL = process.env.SOILTWIN_FRONTEND_URL ?? "http://127.0.0.1:5173";

const shots = [
  { file: "01-digital-soil-twin.png", nav: "Digital Twin", scroll: 260 },
  { file: "02-multi-living-lab-scalability.png", nav: "Scalability", scroll: 0 },
  { file: "03-mrv-evidence-chain.png", nav: "MRV Explorer", scroll: 0 },
  { file: "04-network-overview.png", nav: "Network", scroll: 0 },
  { file: "05-model-validation.png", nav: "Model Quality", scroll: 0 },
];

async function waitForApp(page) {
  for (let i = 0; i < 40; i += 1) {
    try {
      const response = await page.goto(BASE_URL, { waitUntil: "networkidle", timeout: 5000 });
      if (response?.ok()) return;
    } catch {
      await page.waitForTimeout(500);
    }
  }
  throw new Error(`Frontend did not become available at ${BASE_URL}`);
}

async function capture() {
  await fs.mkdir(OUT, { recursive: true });
  const browser = await playwright.chromium.launch();
  const page = await browser.newPage({
    viewport: { width: 1600, height: 1000 },
    deviceScaleFactor: 2,
    colorScheme: "light",
  });
  const browserErrors = [];
  page.on("pageerror", (error) => browserErrors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") browserErrors.push(message.text());
  });
  await waitForApp(page);
  await page.addStyleTag({
    content: `
      *, *::before, *::after { transition: none !important; animation: none !important; }
      .leaflet-control-container { display: none !important; }
    `,
  });
  await page.selectOption("select[aria-label='Selected plot']", "LL1-ES-01");
  await page.waitForLoadState("networkidle");

  for (const shot of shots) {
    await page.getByRole("button", { name: new RegExp(shot.nav, "i") }).click();
    await page.waitForLoadState("networkidle");
    await page.waitForTimeout(1400);
    await page.evaluate((y) => window.scrollTo(0, y), shot.scroll);
    await page.screenshot({
      path: path.join(OUT, shot.file),
      fullPage: false,
      animations: "disabled",
    });
    console.log(`Captured ${shot.file}`);
  }
  await browser.close();
  if (browserErrors.length) {
    throw new Error(`Browser errors during capture:\n${browserErrors.join("\n")}`);
  }
}

capture().catch((error) => {
  console.error(error);
  process.exit(1);
});
