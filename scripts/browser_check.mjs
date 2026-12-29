// Opens public pages in a real browser at three widths. Fails on console errors,
// sideways scrolling, broken images or more than one main heading.
// Usage: node scripts/browser_check.mjs [http://localhost:8000] [screenshot folder]
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || "playwright");

const base = process.argv[2] || "http://localhost:8000";
const folder = process.argv[3];
const paths = ["/", "/about/", "/about/vision-and-mission/", "/specialities/", "/specialities/obstetrics/",
  "/services/", "/services/ultrasound/", "/procedures/", "/procedures/hysteroscopy/", "/doctors/",
  "/doctors/sample-doctor-one/", "/equipment/", "/equipment/fetal-monitor/", "/testimonials/", "/gallery/",
  "/case-library/", "/case-library/sample-case-with-video/", "/book-appointment/", "/contact/",
  "/privacy-policy/", "/kn/", "/kn/about/", "/kn/doctors/", "/kn/book-appointment/", "/kn/contact/"];
const sizes = { phone: [390, 844], tablet: [820, 1180], desktop: [1440, 900] };

const browser = await chromium.launch();
let problems = 0;
await Promise.all(Object.entries(sizes).map(async ([size, [width, height]]) => {
  const context = await browser.newContext({ viewport: { width, height }, reducedMotion: folder ? "reduce" : "no-preference" });
  const page = await context.newPage();
  let messages = [];
  page.on("console", (m) => m.type() === "error" && messages.push(m.text()));
  page.on("pageerror", (e) => messages.push(String(e)));
  for (const path of paths) {
    messages = [];
    const response = await page.goto(base + path, { waitUntil: "load" });
    await page.evaluate(async () => {
      document.documentElement.style.scrollBehavior = "auto";
      for (let y = 0; y < document.body.scrollHeight; y += 700) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 25)); }
      scrollTo(0, 0);
    });
    await page.waitForLoadState("networkidle");
    const found = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - innerWidth,
      broken: [...document.images].filter((i) => i.src.startsWith("http") && !(i.complete && i.naturalWidth)).map((i) => i.src),
      headings: document.querySelectorAll("h1").length,
      noAlt: [...document.images].filter((i) => !i.hasAttribute("alt")).length,
    }));
    if (response.status() !== 200) messages.push(`status ${response.status()}`);
    if (found.overflow > 0) messages.push(`scrolls sideways by ${found.overflow}px`);
    if (found.broken.length) messages.push(`broken images ${found.broken}`);
    if (found.headings !== 1) messages.push(`${found.headings} main headings`);
    if (found.noAlt) messages.push(`${found.noAlt} images without alt`);
    messages.forEach((message) => { problems += 1; console.log(`${size} ${path}: ${message}`); });
    if (folder) await page.screenshot({ path: `${folder}/${size}${path.replaceAll("/", "_")}.png`, fullPage: true });
  }
}));
await browser.close();
console.log(problems ? `${problems} problems` : `All ${paths.length} pages passed at ${Object.keys(sizes).length} widths`);
process.exit(problems ? 1 : 0);
