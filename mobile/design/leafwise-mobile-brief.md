# LeafWise mobile app — design brief (iOS + Android, React Native/Expo)

Design the mobile app UI for LeafWise, an offline crop leaf disease checker for smallholder farmers and extension workers in Nigeria/West Africa. Style: MODERN, SIMPLE TO USE, SPACIOUS. Generous whitespace, large touch targets (>=48px), one clear primary action per screen, big readable type, plain simple English, works on small cheap Android screens (360x800) as well as iPhone. Keep the brand from the existing LeafWise site: forest green, cream, mango accent; Fraunces headings, Inter body; logo is a leaf with a checkmark (attached). No dark mode needed. Light, calm, trustworthy — not clinical, not gamified.

Facts (must stay accurate; do not invent features, stats, testimonials, accounts, social, chat, maps, weather, marketplace, or online features):
- Works fully offline. Photos never leave the phone. No account, no sign-in.
- Supported crops: cassava, corn (maize), pepper, tomato, and potato (tomato and potato disease list is being expanded; design for a list of ~24 conditions, not a fixed 13).
- Flow: take a photo or choose from gallery -> the app checks the photo quality -> result.
- Photo checks (refused before any guess): blurry, too dark, too bright/washed-out, low contrast, too small, not a green leaf. Show the reason and retake tips.
- Result states: (1) Clear result: likely condition + confidence wording, top-3 alternatives, "signs" and "next steps" guidance stored on the phone, concern level (some conditions are high concern); (2) Close call: two likely conditions, banner, possible next steps; (3) Not sure: no guess shown, retake tips; (4) Photo refused (quality reason + tips).
- Always visible safety line: "Guidance, not a diagnosis. For serious or spreading problems, talk to an extension officer." "Healthy" only means none of the known problems was seen. Cassava is hardest; similar-looking conditions.
- Photo tips: one leaf, natural daylight, fill the frame, hold still, plain background helps.

Screens to design (phone frames, iOS + Android feel neutral):
1. First launch / welcome (1-2 simple screens max: what it does, offline + privacy promise, camera permission explanation).
2. Home: big "Take a photo" primary, "Choose from gallery" secondary, short photo tips, supported crops.
3. Camera/capture guidance overlay (leaf framing guide) + photo preview/confirm.
4. Checking (brief loading state).
5. Result — clear result.
6. Result — close call.
7. Result — not sure.
8. Photo refused (e.g. too blurry) with retake.
9. Condition detail / guide (signs, next steps, concern level) — also reachable from a simple "Crop guide" library listing crops and their conditions.
10. About & help (offline/privacy, safety note, how to get the best photo, version, licenses).
Bottom tab bar is optional; keep navigation minimal (Home, Guide, About at most).
