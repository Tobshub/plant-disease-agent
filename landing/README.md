# LeafWise landing page

Static page for LeafWise, the offline leaf check for farmers and extension workers in Nigeria and West Africa.

The design matches the phone app in `mobile/`: a field tool made to be read in sun. White paper, near-black ink, LeafWise green #1D5C38 as the only accent, Atkinson Hyperlegible Next, hairline rows instead of cards, and the app's viewfinder corners as the one signature. See [DESIGN.md](DESIGN.md). It is hand-written Astro and CSS with no client JavaScript.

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

Store links and the licence are not ready yet. Edit `src/site.config.ts`.

| Name | Empty value | When you fill it in |
| --- | --- | --- |
| `PLAY_STORE_URL` | Hero shows “See how a check works” and “Coming to Google Play and the App Store” | A “Get it on Google Play” button |
| `APP_STORE_URL` | Same as above | A “Download on the App Store” button |
| `LICENSE` | Footer says “Not chosen yet” | Licence name, for example `MIT` |
| `LICENSE_URL` | Optional | Link used with `LICENSE` |

Leave a value as `""` until it exists. Do not point a store button at a listing that is not live.

## Fonts, icons and images

- `public/fonts/`: Atkinson Hyperlegible Next by the Braille Institute, Latin subset, WOFF2, the same family the app bundles. Licence in `public/fonts/LICENSES.txt` (SIL Open Font License).
- `src/components/icons.ts`: Solar linear icons by 480 Design (CC BY 4.0), credited in the footer.
- `public/screenshots/`: WebP copies of the app's own screenshots from `mobile/docs/screenshots/`. The leaf photos in them are test images, not farm photos.

Regenerate the PNG icons, the Open Graph image and the WebP screens with:

```bash
npm run render-brand
```
