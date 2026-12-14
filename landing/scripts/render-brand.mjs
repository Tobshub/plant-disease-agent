/**
 * Regenerates favicon, Apple touch icon, Open Graph image, and compressed
 * screenshots from src/assets/logo.svg and docs/images/.
 * Run from landing/: npm run render-brand
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const repo = resolve(root, "..");
const logoSvg = readFileSync(resolve(root, "src/assets/logo.svg"), "utf8");
const logoPath = logoSvg.match(/<path[^>]*\/>/)?.[0];
if (!logoPath) throw new Error("logo.svg is missing its path");

const cream = "#f3eee4";
const green = "#143f27";
const leaf = "#1d5c38";
const ink = "#1c2a22";

function logoSvgColored(color) {
  return Buffer.from(logoSvg.replaceAll("currentColor", color));
}

mkdirSync(resolve(root, "public/screenshots"), { recursive: true });

// A fixed green, so the tab icon stays visible on light and dark chrome.
const faviconSvg = logoSvg.replaceAll("currentColor", leaf);
writeFileSync(resolve(root, "public/favicon.svg"), faviconSvg);
await sharp(Buffer.from(faviconSvg)).resize(32, 32).png().toFile(resolve(root, "public/favicon-32.png"));

const touchLogo = await sharp(logoSvgColored(leaf)).resize(120, 120).png().toBuffer();
await sharp({
  create: { width: 180, height: 180, channels: 4, background: cream },
})
  .composite([{ input: touchLogo, left: 30, top: 30 }])
  .png()
  .toFile(resolve(root, "public/apple-touch-icon.png"));

const og = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="${cream}"/>
  <rect width="440" height="630" fill="${green}"/>
  <g transform="translate(100, 195) scale(7.5)" fill="${cream}">
    ${logoPath}
  </g>
  <text x="504" y="210" font-family="Noto Sans" font-size="76" font-weight="700" fill="${green}">LeafWise</text>
  <rect x="504" y="236" width="88" height="8" fill="#8c4e28"/>
  <text x="504" y="320" font-family="Noto Sans" font-size="40" fill="${ink}">Works offline.</text>
  <text x="504" y="378" font-family="Noto Sans" font-size="40" fill="${ink}">Photos stay on your device.</text>
  <text x="504" y="470" font-family="Noto Sans" font-size="28" fill="#24382c">Cassava, corn, pepper, and tomato</text>
  <text x="504" y="522" font-family="Noto Sans" font-size="26" fill="#24382c">Guidance, not a diagnosis.</text>
</svg>`;

await sharp(Buffer.from(og)).png({ compressionLevel: 9 }).toFile(resolve(root, "public/og.png"));

const shots = [
  ["docs/images/accepted-result.png", "public/screenshots/accepted.webp"],
  ["docs/images/uncertain-result.png", "public/screenshots/uncertain.webp"],
  ["docs/images/quality-rejected.png", "public/screenshots/quality-rejected.webp"],
];

for (const [src, dest] of shots) {
  const info = await sharp(resolve(repo, src))
    .resize({ width: 960 })
    .webp({ quality: 68 })
    .toFile(resolve(root, dest));
  console.log(dest, `${info.width}x${info.height}`, `${info.size} bytes`);
}

console.log("brand assets written");
