# LeafWise landing page: design notes

The page follows the phone app's design (`mobile/DESIGN.md`) and the same two skills: [frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) by Anthropic and [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0).

## Audit of the previous page

| Sign | Where |
|---|---|
| Cream background, high-contrast serif display (Fraunces), warm mango accent | Whole page |
| Decorative illustration (sun and three leaves) instead of the product | Hero |
| Floating card over the illustration | Hero |
| Tracked eyebrow labels above every heading | Every section |
| Content cut into identical rounded cards | Problem, crops, results |
| Pill badges for status | Results |
| Meta strings joined with middle dots | Footer |
| Screens from the computer version, not the phone app | Results |

Verdict: heavy slop, so the full process was used.

## Direction

- **Product.** A phone app for farmers and extension workers that looks at a photo of one cassava, corn, pepper, potato or tomato leaf and, without internet, names the closest of 24 known conditions or says it is not sure.
- **Character.** Plain-spoken, sturdy, honest about doubt.
- **World.** Field work under hard sun: a camera held over a leaf, printed field sheets.
- **Moment.** The score rail: match strength drawn against the 65% line the app uses to decide, set large with the two real examples from the app screens.
- **Signature.** The app's viewfinder corners, used once on the page, around the crops LeafWise knows. (They also appear inside the app screens themselves, and the logo is a leaf inside the same corners.)

## Tokens

Same as the app: Paper #FFFFFF, Ink #0F1411, Field grey #494F4B, Raised #F1F4F2, Line #CDD2CF, LeafWise green #1D5C38. Amber #855400 and red #B42318 only for the moderate and high concern dots and the "Photo not usable" status.

Type is Atkinson Hyperlegible Next at 400, 500 and 600. Display 72/76 (40/44 on phones), section titles 40/46 (30/36), titles 24/30, lead 21/32, body 18/28 (17/26), captions 15/22. Sentence case, no italics, no all caps.

Layout: 1200 content width, 32 page edges (24 on phones), sections separated by one hairline, text left-aligned. Buttons follow shadcn/ui Button (primary, outline, ghost) at 56 px like the app; the FAQ follows shadcn/ui Accordion, built on `<details>` so the page needs no JavaScript.

Motion: only colour changes on hover and the FAQ chevron turning when a question opens. None with reduced motion.

## Second audit (on the built page)

| Found | Fix |
|---|---|
| Crop list left a tall empty column beside it | Crop names and the section heading share the top row; the 13 conditions sit in two columns below |
| Hero visual small next to a wide empty band | Larger result screen and display size |
| "4 crops. 13 conditions." heading ended in periods | "4 crops, 13 conditions" (the approved hero headline keeps its period) |
| Old Open Graph image and favicons in Fraunces, cream and mango | Regenerated in white, ink and green with Atkinson |
| Alt text for the checking screen described it wrongly | Matches the screen: photo quality passed, comparing with 13 conditions |
