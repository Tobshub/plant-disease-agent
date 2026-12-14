# LeafWise landing page

Static page for the offline plant-leaf check. The name **LeafWise** is used only here. The Python package and the repository stay **Plant Disease Agent**.

The page is for farmers and extension workers on a phone, including a slow connection. A short section at the bottom is for developers and judges. It ships as HTML and CSS, with no client-side JavaScript.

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

Do not deploy until you mean to. The project is ready to connect.

In the Cloudflare Pages dashboard, set:

| Setting | Value |
| --- | --- |
| Root directory | `landing` |
| Build command | `npm run build` |
| Build output directory | `dist` |

From this folder, the same build is what `wrangler.toml` points at (`pages_build_output_dir = "./dist"`):

```bash
npm run build
npx wrangler pages deploy dist
```

`public/_headers` is copied into `dist/_headers`. It sets a content security policy with no scripts, and long-lived caching for the screenshots and icons.

When the public URL is known, set `SITE_ORIGIN` in `src/site.config.ts` (no trailing slash) so the Open Graph image link is absolute.

## Placeholders

Download, demo video, and license are not in the repository yet. Edit one file:

`landing/src/site.config.ts`

| Name | Empty value | When you fill it in |
| --- | --- | --- |
| `DOWNLOAD_URL` | Button says “Download coming soon” | Full `https` link. The button says “Download for computer” |
| `DEMO_VIDEO_URL` | Button says “Demo video coming soon” | Full `https` link. The button says “Watch the demo” |
| `LICENSE` | Footer says “License coming soon” | License name, for example `MIT` |
| `LICENSE_URL` | Optional | Link used with `LICENSE` |

Leave a value as `""` until it exists. Do not point the download at a build that has not been made. The packaging script has not been built or tested on a clean machine.

## Brand images

`src/assets/logo.svg` is the one-color mark (leaf, scan bar, check). Favicon, Apple touch icon, and `public/og.png` are generated from it:

```bash
npm run render-brand
```

That command also rebuilds the WebP screenshots from `docs/images/`. Those screenshots use test images, not farm photos, and the page says so.

## What the page will not claim

Copy follows the landing-page plan. It does not invent accuracy, testimonials, phone-app support, or a finished desktop download. Figures on the page are the ones already in the README and in `docs/06-evaluation.md` and `docs/licensed_photo_results.md`.
