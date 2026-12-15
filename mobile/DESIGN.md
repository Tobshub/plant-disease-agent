# LeafWise mobile: design notes

How the interface was designed and why it looks the way it does. The process
followed two skills:

- [frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) by Anthropic
- [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), CC BY 4.0. The audit list and token ranges below are adapted from it.

## 1. Audit of the previous design

The first mobile design (Claude Design, 2026-12-15) was rejected as "so AI core". Audit against unslop's signs list and frontend-design's list of common generated looks:

| Sign | Where |
|---|---|
| Warm cream background with a high-contrast serif display and a warm accent. frontend-design lists this as the most common generated look | Every screen (cream, Fraunces, mango, carried over from the landing page) |
| Content cut into identical rounded cards with the same soft shadow | Home tips, crop guide, result sections |
| Placeholder copy ("Sample condition A/B/C") | Crop guide, condition detail |
| Centred, stacked hero with nothing specific to the product | Welcome, home |
| Screens could belong to any wellness or note app: nothing showed the photo, the score or the decision rule | Result screens |
| Small type and pale secondary text, hard to read outdoors | Captions, tips, severity labels |

A later plain build (cloud agent, before the redesign) had fixed the cards but was a default system-font list with nothing particular to LeafWise.

Verdict: heavy slop, so the full process was used. The owner asked for the redesign to go ahead without an approval step.

## 2. Direction

- **Product.** A phone tool for farmers and extension workers in Nigeria that looks at a photo of one cassava, corn, pepper, potato or tomato leaf and, without internet, names the closest of 24 known conditions or says it is not sure.
- **Character.** Plain-spoken, sturdy, honest about doubt.
- **World.** Field work under hard sun: a camera held over a leaf, printed field sheets, seed-sack labels. Bright light means maximum contrast, big type and big targets.
- **Moments.** (1) The farmer's own leaf photo, shown large on preview, checking and results. (2) The score rail on results: the match strength drawn as a thick bar against a black marker at the 65% line the app uses to decide, so "clear" and "not sure" can be seen, not just read.
- **Signature.** Camera viewfinder corner marks. They frame the leaf photo, and on Home they frame the list of crops the app knows (what belongs in the viewfinder). They are used nowhere else in the UI; the logo is the same corners around a leaf.

### Checked against the generic default

A first plan used a pale green tinted background with rounded cards and a leaf illustration on the welcome screen. Working the same brief as "any plant app" landed in the same place, so that plan was replaced: surfaces went to pure white and neutral greys, cards became plain sections and hairline rows, and the illustration was dropped in favour of the user's own photo and the crop names set large.

## 3. Tokens

### Colour

| Name | Hex | Use |
|---|---|---|
| Paper | #FFFFFF | Background. Pure white reads best in sun |
| Ink | #0F1411 | Primary text, viewfinder marks, threshold marker, outline buttons |
| Field grey | #494F4B | Secondary text (7.9:1 on white) |
| Raised | #F1F4F2 | Icon wells, safety note, empty part of the rail |
| Line | #CDD2CF | Row dividers and footer edge, stronger than a hairline so it survives glare |
| LeafWise green | #1D5C38 | The one accent, from the logo: primary button, clear result, crop names, active tab (8.2:1 on white) |
| Close-call amber | #855400 | Only on the close-call status and its rails (6.7:1) |
| Refused red | #B42318 | Only on the photo-refused status, its reason markers and high-concern dots |

No gradients, glows, coloured shadows or tinted surfaces. Status colours mean one thing each.

### Type

[Atkinson Hyperlegible Next](https://www.brailleinstitute.org/freefont/) by the Braille Institute, a face drawn so similar letters (I l 1, O 0, rn m) cannot be confused. That suits low-end screens in bright light and readers of English as a second language. One family, three weights (400, 500, 600), no italics, no all caps.

| Role | Size / line | Weight |
|---|---|---|
| Caption | 15 / 22 | 400 |
| Body | 17 / 26 | 400 |
| Lead and buttons | 19 / 28 | 400, buttons 600 |
| Title | 24 / 30 | 500 |
| Display | 32 / 38 | 500 |
| Figure (match %) | 44 / 48 | 500, tabular |

Body is larger than unslop's desktop token (14 to 15) on purpose: the app is read at arm's length outdoors.

### Layout

- 360 x 800 dp is the design size. Page edges 24, section gaps 32 to 40, row gaps 12 to 16, all on a 4 dp grid.
- Left-aligned text everywhere.
- Actions sit in a sticky footer at the bottom of each screen, in the thumb zone: one primary (filled green, 56 dp tall) and at most one secondary (2 px ink outline, 56 dp).
- Results put the safety line in that footer so it is always on screen.
- Radius by size: 4 for marks and rails, 10 to 12 for buttons and the safety note.

```text
Home                         Result (clear)
+--------------------------+ +--------------------------+
| [leaf] LeafWise          | | < Back                   |
| Check a leaf             | | ┌ ─────────────────── ┐  |
| Take a photo of one ...  | |   leaf photo             |
| ┌                     ┐  | | └ ─────────────────── ┘  |
|  Crops LeafWise knows    | | (v) Clear result         |
|  Cassava     Corn        | | Corn                     |
|  Pepper      Tomato      | | Gray Leaf Spot           |
| └                     ┘  | | 85% match                |
| For a good photo         | | ████████████|██░░░░      |
|  sun   Daylight ...      | | | A clear result needs 65%|
|  leaf  Get close ...     | |--------------------------|
|--------------------------| | (!) Guidance, not a ...  |
| [ Take a photo        ]  | | [ Check another leaf  ]  |
| [ Choose from gallery ]  | | [ Open in crop guide  ]  |
| Home    Guide    About   | +--------------------------+
+--------------------------+
```

### Components and icons

- Components come from [React Native Reusables](https://reactnativereusables.com) (the shadcn/ui port, added with `npx @react-native-reusables/cli@latest add`): Button, Text and the Icon wrapper, re-tuned to the tokens above. NativeWind 4 classes.
- Icons are [Solar](https://solar-icons.dev) linear icons by 480 Design (CC BY 4.0, credited on the About screen), imported one by one through the adapted Icon wrapper: 24 px, 1.75 stroke, in the text colour of their row.

### Motion

Only what answers a tap: pressed buttons darken, the checking screen shows a spinner on the active step. No entrance animations.

## 4. Copy rules

- Say what happened and what to do: "It is blurry. Hold the phone still and tap the leaf to focus."
- Never claim more than the model does. "Clear result" means the match passed the 65% line, and the safety line is always visible on results: "Guidance, not a diagnosis. For serious or spreading problems, talk to an extension officer."
- Below the line the app says "LeafWise cannot name this leaf" and shows no guidance, only the closest matches marked "for reference only".
- No exclamation marks, no hype words, sentence case, no trailing periods on labels and buttons. A unit test enforces the first two.

## 5. Second audit (on the built screens)

Run on the 360 x 800 screenshots in `docs/screenshots/`:

| Found | Fix |
|---|---|
| Safety line below the fold on result screens | Moved into the sticky footer on clear, close-call and not-sure results |
| Mixed percentage formats (14% next to 9.9%) | Whole numbers everywhere, "<1%" for tiny values |
| Large empty band under short content (welcome step 1, checking) | Content centred vertically on those screens |
| "Hand with stars" icon for "hold still" read as a sparkle | Replaced with the phone icon |
| Tab icons larger than the rest | All icons 24 px |
| Close-call preview used a photo of cassava flowers | Preview uses a cassava leaf photo |

Still open: the result footer takes about a third of the screen on 800 dp tall phones. Check it on a real device before changing it.

## 6. Notes for later

- "Close call" (ambiguous) cannot happen with the current thresholds: a top match of at least 65% leaves at most 35% for the second, so the gap is always at least 30 points. The screen is built and tested for when the thresholds change. The web preview shows it with test thresholds.
- Translations: every interface string is in `src/i18n/en.ts`. The disease guidance comes from `data/disease_info.json` and needs its own reviewed translation per language.
