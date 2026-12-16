// Regenerate static/og-image.png (the link preview shown by LinkedIn, Slack, etc.)
// as a screenshot of the built Home page, after the boot screen, in the dark theme.
//
//   python -m portfolio build && npm run og-image
//
// On macOS 12 or older, set PUPPETEER_EXECUTABLE_PATH to your installed Chrome (see README).
const http = require("http");
const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer");

const root = path.join(__dirname, "..");
const dist = path.join(root, "dist");
const out = path.join(root, "static", "og-image.png");
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".png": "image/png" };

const server = http.createServer((req, res) => {
  let file = path.join(dist, decodeURIComponent(req.url.split("?")[0]));
  if (file.endsWith("/")) file = path.join(file, "index.html");
  fs.readFile(file, (err, body) => {
    if (err) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { "Content-Type": types[path.extname(file)] || "application/octet-stream" });
    res.end(body);
  });
});

server.listen(0, async () => {
  const { port } = server.address();
  const browser = await puppeteer.launch();
  try {
    const page = await browser.newPage();
    await page.evaluateOnNewDocument(() => sessionStorage.setItem("booted", "1"));
    await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "dark" }]);
    // Lay the page out at 1440×756 (same 1.91:1 shape) and scale to 1200×630, so the whole
    // hero (headline, intro and buttons) fits in the frame.
    await page.setViewport({ width: 1440, height: 756, deviceScaleFactor: 1200 / 1440 });
    await page.goto(`http://localhost:${port}/`, { waitUntil: "networkidle0" });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: out });
    console.log(`Saved ${path.relative(root, out)} (1200×630)`);
  } finally {
    await browser.close();
    server.close();
  }
});
