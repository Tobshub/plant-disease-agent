# LeafWise landing page

Static page for the offline plant-leaf check. **LeafWise** is the name on this page. The Python package and the repository stay **Plant Disease Agent**.

The layout follows the Claude Design export: Fraunces and Inter, forest / cream / mango, and the leaf illustration in the hero. It is hand-written Astro and CSS. The export’s React runtime is not shipped.

## Build

From this folder:

```bash
npm install
npm run build
```

- Build command: `npm run build`
- Output directory: `dist`

Preview the built site:

```bash
npm run preview
```

## Cloudflare Pages

Do not deploy until you mean to.

| Setting | Value |
| --- | --- |
| Root directory | `landing` |
| Build command | `npm run build` |
| Build output directory | `dist` |

`wrangler.toml` sets `pages_build_output_dir = "./dist"`. `public/_headers` is copied into `dist/_headers`. It allows self-hosted fonts and inlined CSS, and blocks scripts.

When the public URL is known, set `SITE_ORIGIN` in `src/site.config.ts` (no trailing slash) so the Open Graph image link is absolute.

## Placeholders

Download, demo video, and license are not in the repository yet. Edit `src/site.config.ts`.

| Name | Empty value | When you fill it in |
| --- | --- | --- |
| `DOWNLOAD_URL` | “Download for computer” with a Coming soon tag | The button becomes a link |
| `DEMO_VIDEO_URL` | “Watch demo” with a Coming soon tag | The button becomes a link |
| `LICENSE` | Footer says “License coming soon” | License name, for example `MIT` |
| `LICENSE_URL` | Optional | Link used with `LICENSE` |

Leave a value as `""` until it exists. Do not point the download at a build that has not been made.

## Fonts and brand images

Latin subsets of Fraunces and Inter (variable, woff2) live in `public/fonts/`. Licenses are in `public/fonts/LICENSES.txt` (SIL Open Font License).

`public/favicon.svg` is the one-color leaf mark. Regenerate the PNG icons, Open Graph image, and WebP screenshots with:

```bash
npm run render-brand
```

The result screenshots are compressed copies of `docs/images/`. They are test images, not farm photos.
