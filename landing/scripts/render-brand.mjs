/**
 * Regenerates favicon PNGs, the Open Graph image, and compressed screenshots.
 * Run from landing/: npm run render-brand
 */
import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const repo = resolve(root, "..");
const logo = readFileSync(resolve(root, "public/favicon.svg"));
const cream = "#FBF6EA";
const forest = "#0F3D2A";
const leaf = "#2F7D4A";
const ink = "#1B2A21";

await sharp(logo).resize(32, 32).png().toFile(resolve(root, "public/favicon-32.png"));

const touchLogo = await sharp(logo).resize(120, 120).png().toBuffer();
await sharp({
  create: { width: 180, height: 180, channels: 4, background: cream },
})
  .composite([{ input: touchLogo, left: 30, top: 30 }])
  .png()
  .toFile(resolve(root, "public/apple-touch-icon.png"));

const og = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="${cream}"/>
  <rect width="440" height="630" fill="${forest}"/>
  <g transform="translate(108, 195) scale(7)" fill="${cream}">
    <path fill-rule="evenodd" d="M16 1.5C10.4 6.8 4.5 12 4.5 19.5c0 6.2 4.8 10 9.7 10.6L14 32h4l-.2-1.9c4.9-.6 9.7-4.4 9.7-10.6C27.5 12 21.6 6.8 16 1.5zM8 12.2h16v2.6H8zm4.2 6.2 3.6 3.6 6.4-7.2 2.4 2.1-8.8 10-6-6z"/>
  </g>
  <text x="500" y="200" font-family="Fraunces, Georgia, serif" font-size="72" font-weight="800" fill="${forest}">LeafWise</text>
  <rect x="500" y="228" width="84" height="8" fill="#F2A93B"/>
  <text x="500" y="310" font-family="Fraunces, Georgia, serif" font-size="40" font-weight="800" fill="${ink}">Works offline.</text>
  <text x="500" y="368" font-family="Fraunces, Georgia, serif" font-size="40" font-weight="800" fill="${leaf}">Photos stay on your device.</text>
  <text x="500" y="470" font-family="Inter, sans-serif" font-size="26" fill="#34433A">Cassava, corn, pepper, and tomato</text>
  <text x="500" y="522" font-family="Inter, sans-serif" font-size="24" fill="#4A5A50">Guidance, not a diagnosis.</text>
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
