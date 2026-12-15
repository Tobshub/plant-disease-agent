# LeafWise mobile app

Expo / React Native app for Android and iOS. It checks a photo of one cassava,
corn, pepper or tomato leaf fully offline, with the same quality checks and
decision rules as the Python app in `app/`. No network calls, no accounts, no
analytics.

Design notes: [DESIGN.md](DESIGN.md). Screenshots: [docs/screenshots](docs/screenshots).

## Stack

| | Version |
|---|---|
| Expo SDK | 57 (expo 57.0.x, React Native 0.86, React 19.2) |
| Router | expo-router 57 (routes in `src/app`) |
| Styling | NativeWind 4.2.7 + Tailwind CSS 3.4 |
| Components | React Native Reusables (shadcn/ui port) via `@react-native-reusables/cli`. **Never install the npm package `react-native-reusables`**: it is a security placeholder, not the project |
| Icons | `@solar-icons/react-native` 2.8.0, imported per icon (`@solar-icons/react-native/linear/camera`) |
| On-device model | `onnxruntime-react-native` 1.24.3, CPU |
| Photos | expo-image-picker (camera and gallery), expo-image-manipulator |
| Font | Atkinson Hyperlegible Next (SIL OFL, files in `assets/fonts`) |
| Tests | Jest (jest-expo preset) |

## Layout

```text
mobile/
  src/app/            screens (expo-router)
  src/core/           pure TypeScript ports of the Python logic, no React Native imports
    quality.ts        app/image_quality.py: too small, dark, bright, low contrast, blurry, not a leaf
    decide.ts         app/inference.py: softmax, top 3, uncertain < 0.65, ambiguous margin < 0.15
    knowledge.ts      app/knowledge_base.py: coverage check, fallback entry, split_label
    png.ts            PNG decoder for the analysis image, model input tensor
    analyze.ts        quality gate first, model only on accepted photos (run_if_quality_ok)
  src/engine/         photo picking, resizing, onnxruntime session; *.web.ts preview stubs
  src/i18n/           all interface strings (en.ts) and t()
  src/components/     Reusables components (ui/) and LeafWise pieces
  assets/model/       leafwise.onnx (generated) + model-manifest.json
  assets/data/        labels.json, disease_info.json (copied) + manifest.json
  scripts/            export_mobile_model.py, make_golden.py, sync-assets.mjs
  test/               Jest tests and PNG golden fixtures from the Python app
  plugins/            local Expo config plugin for onnxruntime
```

## Setup

Requires Node 20+ and, for native builds, Android Studio and/or Xcode or an [EAS](https://expo.dev/eas) account.

```sh
cd mobile
npm install
npm run verify     # assets in sync, typecheck, lint, tests
```

## Model and data

Never edit `models/**/*.onnx`, `models/**/labels.json` or `data/disease_info.json` from here. The mobile copies are generated:

```sh
# from the repo root, once
python -m venv .venv && .venv/bin/pip install -r mobile/scripts/requirements.txt

# 1. Build the on-device model from models/leafwise-24/plant_disease_fp32.onnx
.venv/bin/python mobile/scripts/export_mobile_model.py
# 2. Copy labels + guidance into mobile/assets/data and check every label has guidance
cd mobile && npm run sync
# 3. Regenerate the golden fixtures from the Python app, then run the tests
cd .. && .venv/bin/python mobile/scripts/make_golden.py && cd mobile && npm test
```

What the export does: wraps the network so it takes the 512 px analysis image as float32 RGB (0-255, NHWC) and resizes it to 224 x 224 inside the graph (bilinear with antialiasing, like PIL), then applies ImageNet normalisation. Weights are stored as float16 (3.1 MB); inputs and outputs stay float32. It then compares the result with the Python pipeline on the repo's test photos and fails below 95% top-1 agreement. Last run (24-class model): 48 of 49 photos that pass the quality gate gave the same top answer and 49 of 49 the same status, max probability difference 0.031. The one different top answer is an over-exposed banana photo where the two top classes are tied at 30.6% and both builds say "not sure". On 1,016 images from the retrain test split, the float16 phone model and the FP32 model agreed on the top answer for 99.9% and on the status for 99.8%. **Do not use int8**: it broke the original model (4 to 6 of 27 answers kept) and the 24-class model (6.4% test top-1).

### Which model the app bundles

The app bundles the 24-class model from `models/leafwise-24/` (cassava, corn, pepper, potato and tomato). The original 13-class model in `models/` is kept unchanged as a reference and is not bundled. To change models later:

1. Put the new FP32 model and its `labels.json` in a new folder under `models/`, point `app/paths.py`, `mobile/scripts/export_mobile_model.py`, `mobile/scripts/make_golden.py` and `mobile/scripts/sync-assets.mjs` at it, and add guidance for every new label to `data/disease_info.json`.
2. Run the three steps above. `sync` fails if any label lacks guidance, and the app shows an error screen instead of checking leaves if a bundled label has no guidance.
3. The class count comes from `labels.json`; the app has no hard-coded classes. The crop list on Home and in the guide is built from the guidance file.
4. Keep 224 x 224 input, ImageNet normalisation and one `logits` output, or update the export script.

## Run in development

The app needs a development build (onnxruntime is native code, so Expo Go cannot run it).

```sh
npx eas login
npx eas init                                  # links the project, sets EAS_PROJECT_ID
npx eas build --profile development --platform android   # installable APK with the dev client
npx eas build --profile development --platform ios       # needs an Apple developer account
npm start                                      # then open the dev build on the phone
```

Or locally with the SDKs installed: `npx expo run:android` / `npx expo run:ios`.

`npm run web` opens a browser preview of the interface. The leaf check does not run on web; add `?demo=clear`, `close`, `unsure` or `refused` to `/check/result` (also `/check/preview`, `/check/checking`) to see each state with real outputs for the licensed test photos.

## Builds and store submission

| Profile | Output | Use |
|---|---|---|
| `development` | Android APK / iOS device build with dev client | Daily development |
| `preview` | Android APK, iOS ad hoc | Testers, sideloading |
| `production` | Android AAB, iOS App Store build, version auto-increment | Stores |

```sh
npx eas build --profile production --platform all
npx eas submit --profile production --platform android   # Play Console internal track, as a draft
npx eas submit --profile production --platform ios       # App Store Connect / TestFlight
```

### Before the first store build (owner decisions)

- **Bundle id.** `com.leafwise.app` is a placeholder in `app.config.ts` (override with `LEAFWISE_BUNDLE_ID`). Check it is free in Play Console and App Store Connect. It cannot change after the first upload.
- **Signing.** Let EAS create and hold the Android upload key and iOS certificates (`eas credentials`), or upload your own. Turn on Play App Signing.
- **Play submission.** Create a Google Cloud service account with Play Console access and add its JSON key to `eas.json` (`serviceAccountKeyPath`) or EAS secrets. The first Android upload has to be done by hand in Play Console.
- **iOS submission.** Add `ascAppId` and `appleTeamId` to `eas.json` after creating the app in App Store Connect.
- **Store listings.** Name, short and full description, screenshots (`docs/screenshots` are web previews, so take real device ones), feature graphic, category, content rating, a privacy policy URL, and the Data safety (Play) and App Privacy (Apple) forms. The app collects no data; photos stay on the phone.
- **Licence.** The repo has no licence yet. Some training data is non-commercial only (Kaggle cassava, PlantSeg); settle that before charging for the app.

Permissions: only the camera asks at runtime (Android `CAMERA`, iOS `NSCameraUsageDescription`). The gallery uses the system photo picker, which needs no permission; `NSPhotoLibraryUsageDescription` is still set because the picker library declares it. Microphone and storage permissions are removed on Android. The Android build keeps React Native's default `INTERNET` permission (the app makes no network calls). Removing it is possible but untested.

## Known issues and what is not verified

- **No native build has been run yet.** Everything above was checked with Jest, `tsc`, ESLint, `expo-doctor`, `expo export` for Android, iOS and web, `expo prebuild`, and web screenshots. Gradle, Xcode, onnxruntime on a real phone, the camera and memory use on low-end phones still need a device test.
- **onnxruntime-react-native 1.24.3 linking.** The package ships no `react-native.config.js`, so Expo autolinking skips it and the app crashes with "Cannot read property 'install' of null". `react-native.config.js` in this folder adds the same config as microsoft/onnxruntime PR #28266 (merged, not released). Remove it once a release includes the fix. The package's own config plugin is not used.
- **Native onnxruntime version.** The package's Gradle file asks for `onnxruntime-android:latest.integration`. `plugins/with-onnxruntime.js` pins it to 1.24.3 to match the JS package.
- **fp16 speed** on phone CPUs and the in-graph antialiased resize on ARM are not measured.
- **Quality thresholds** were tuned on photos of 512 px or less. The app measures a 512 px copy of each photo for that reason, but the thresholds have not been re-tuned on real phone photos.
- **"Close call" never shows with the current thresholds** (see DESIGN.md).
- `fast-png` is not used on purpose: it creates a `TextDecoder('latin1')` at load, which Expo's UTF-8-only TextDecoder rejects.

## Credits

Solar icons by 480 Design (CC BY 4.0). Atkinson Hyperlegible Next by the Braille Institute (SIL OFL 1.1). ONNX Runtime by Microsoft (MIT). React Native Reusables (MIT). The design review followed [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0). Test photos: see `data/test_images/licensed/SOURCES.md`.
