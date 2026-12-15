/**
 * Regenerates the favicon PNGs, the Open Graph image and the WebP app screens.
 * Run from landing/: npm run render-brand
 *
 * The app screens come from the phone app's own screenshots in mobile/docs/screenshots/.
 * Set SHOTS=/path/to/screenshots to read them from somewhere else.
 * The Open Graph text uses Atkinson Hyperlegible, so have it installed for the render.
 */
import { existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const repo = resolve(root, "..");
const logo = readFileSync(resolve(root, "public/favicon.svg"));
const paper = "#FFFFFF";
const ink = "#0F1411";
const grey = "#494F4B";
const line = "#CDD2CF";
const green = "#1D5C38";

await sharp(logo).resize(32, 32).png().toFile(resolve(root, "public/favicon-32.png"));

const touchLogo = await sharp(logo).resize(120, 120).png().toBuffer();
await sharp({ create: { width: 180, height: 180, channels: 4, background: paper } })
  .composite([{ input: touchLogo, left: 30, top: 30 }])
  .png()
  .toFile(resolve(root, "public/apple-touch-icon.png"));

const mark = "M16 1.5C10.4 6.8 4.5 12 4.5 19.5c0 6.2 4.8 10 9.7 10.6L14 32h4l-.2-1.9c4.9-.6 9.7-4.4 9.7-10.6C27.5 12 21.6 6.8 16 1.5zM8 12.2h16v2.6H8zm4.2 6.2 3.6 3.6 6.4-7.2 2.4 2.1-8.8 10-6-6z";
const font = "'Atkinson Hyperlegible Next', 'Atkinson Hyperlegible', sans-serif";
// Viewfinder corners, the LeafWise signature, around the crop line.
const corner = (x, y, dx, dy) => `<path d="M${x} ${y + dy * 36}V${y}H${x + dx * 36}" fill="none" stroke="${ink}" stroke-width="6"/>`;
const og = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="${paper}"/>
  <g transform="translate(96, 84) scale(1.75)" fill="${green}"><path fill-rule="evenodd" d="${mark}"/></g>
  <text x="160" y="128" font-family="${font}" font-size="40" font-weight="600" fill="${ink}">LeafWise</text>
  <text x="96" y="268" font-family="${font}" font-size="76" font-weight="500" fill="${ink}">Spot leaf disease from</text>
  <text x="96" y="356" font-family="${font}" font-size="76" font-weight="500" fill="${ink}">a photo, offline.</text>
  ${corner(96, 420, 1, 1)}${corner(1104, 420, -1, 1)}${corner(96, 548, 1, -1)}${corner(1104, 548, -1, -1)}
  <text x="136" y="496" font-family="${font}" font-size="32" fill="${green}">Cassava, corn, pepper, potato and tomato. No internet needed.</text>
  <rect x="0" y="626" width="1200" height="4" fill="${line}"/>
  <text x="1104" y="128" text-anchor="end" font-family="${font}" font-size="26" fill="${grey}">For Android and iPhone</text>
</svg>`;

await sharp(Buffer.from(og)).png({ compressionLevel: 9 }).toFile(resolve(root, "public/og.png"));

const shotsDir = process.env.SHOTS ?? resolve(repo, "mobile/docs/screenshots");
if (!existsSync(shotsDir)) {
  console.log(`No app screenshots at ${shotsDir}; kept the WebP screens in public/screenshots/`);
} else {
  const shots = [
    ["03-home.png", "home.webp"],
    ["04-preview.png", "preview.webp"],
    ["05-checking.png", "checking.webp"],
    ["06-result-clear.png", "result-clear.webp"],
    ["06-result-clear.png", "result-clear-top.webp", { left: 0, top: 0, width: 720, height: 1132 }],
    ["08-result-not-sure.png", "result-not-sure.webp"],
    ["09-photo-refused.png", "photo-refused.webp"],
  ];
  for (const [src, dest, crop] of shots) {
    let img = sharp(resolve(shotsDir, src));
    if (crop) img = img.extract(crop);
    const info = await img.webp({ quality: 80 }).toFile(resolve(root, "public/screenshots", dest));
    console.log(dest, `${info.width}x${info.height}`, `${info.size} bytes`);
  }
}

console.log("brand assets written");
