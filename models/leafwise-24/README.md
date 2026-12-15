# LeafWise 24-class model

This folder holds the model the app runs. The original 13-class model and labels in
`models/` are kept unchanged as the reference this model was checked against.

| File | What it is |
| --- | --- |
| `plant_disease_fp32.onnx` | MobileNetV3-Small, FP32, ONNX opset 17. Input `image` 1 x 3 x 224 x 224 (ImageNet normalisation), output `logits` 1 x 24. 6.2 MB. |
| `labels.json` | The 24 class names. The first 13 are the original classes in the original order. |
| `export_report.json` | Export checks for each variant, written by the training notebook. |
| `evaluation/` | Test-split metrics, per-class metrics, confusion matrix and accuracy by image source. |

The phone app does not load this file directly. `mobile/scripts/export_mobile_model.py`
builds `mobile/assets/model/leafwise.onnx` from it (float16 weights, resize and
normalisation inside the graph, 3.1 MB). int8 is not used: it dropped test top-1 to 6.4%.

## Classes

| Crop | Conditions |
| --- | --- |
| Cassava | Healthy, Mosaic Virus, Green Mottle, Brown Streak, Bacterial Blight |
| Corn | Healthy, Rust, Northern Leaf Blight, Gray Leaf Spot |
| Pepper | Healthy, Bacterial Spot |
| Tomato | Healthy, Late Blight, Yellow Leaf Curl Virus, Bacterial Spot, Early Blight, Septoria Leaf Spot, Target Spot, Leaf Mold, Spider Mites, Mosaic Virus |
| Potato | Early Blight, Late Blight, Healthy |

Spider mites are a pest, not a disease; the guidance says so.

## Training

- Data: `cqin/unified_plant_disease` on Hugging Face, filtered to these 24 classes.
  Images were split 70/15/15 by perceptual hash so near-duplicates stay in one split.
  25,915 training, 5,563 validation and 5,594 test images.
- The dataset combines sources with different licences, some non-commercial. Check the
  licences before any commercial use.
- 14 epochs, seed 42, best validation macro F1 0.892.
- Potato healthy has few images (154 in total, 27 in test).

## Results on the held-out test split (5,594 images)

| Metric | Value |
| --- | --- |
| Top-1 accuracy | 88.0% |
| Top-3 accuracy | 97.4% |
| Macro F1 | 88.9% |
| Top-1 on the original 13 classes (3,243 images) | 83.8% (84.3% if only the 13 original outputs are compared) |
| Original 13-class model, for comparison | 82.9% top-1, 97.5% top-3, 84.4% macro F1, on its own different test split |

Accuracy depends heavily on where the photo came from:

| Image source | Test images | Top-1 |
| --- | --- | --- |
| PlantVillage (single leaves, plain background) | 3,646 | 98.9% |
| Cassava field photos | 1,498 | 69.2% |
| PlantSeg (field photos) | 188 | 64.4% |
| PlantDoc (field photos) | 217 | 52.5% |
| OLID | 45 | 100% |

About 90% of the new tomato and potato images (13,882 of 15,380) are PlantVillage images, so their test scores
(87-100% F1 per class) are likely higher than what farmers will see with phone photos in
the field. Cassava classes remain the weakest (57-80% F1).

## Checks against real photos in this repo

`docs/licensed_photo_results.md` runs Wikimedia Commons photos through the full app
pipeline. Compared with the original model on the same photos:

- Tomato early blight, which the original model could not know, is now named correctly.
- Cassava mosaic and cassava brown streak photos, which the original model marked
  "not sure" with the right answer in its top 3, are now accepted as cassava healthy
  (74% and 72%).
- The tomato healthy photo is accepted as tomato mosaic virus (78%).
- More out-of-domain photos are accepted: a rose photo (tomato healthy, 88%) joins
  banana, spinach and mixed-plant photos. The synthetic two-colour frame in
  `data/test_images/uncertain_split.png` is accepted as potato healthy (92%); a test
  records this as a known failure.

These are small samples (11 leaf originals, 9 out-of-domain originals), but they point the
same way as the source table: field photos are harder than the test score suggests.

## Confidence thresholds

The app keeps its thresholds at 65% minimum confidence and 15 points minimum margin.
Measured on 1,016 images rebuilt from the test split (71% PlantVillage, so slightly
easier than the full split: 91.1% top-1):

| Minimum confidence | Accepted | Correct when accepted | Wrong and accepted | Out-of-domain photos accepted (of 15) |
| --- | --- | --- | --- | --- |
| 0.65 (current) | 92.0% | 94.9% | 4.7% | 12 |
| 0.75 | 89.1% | 96.0% | 3.5% | 11 |
| 0.80 | 86.8% | 96.7% | 2.9% | 9 |
| 0.90 | 81.1% | 97.8% | 1.8% | 5 |

On the non-PlantVillage images in that set, acceptance at 0.65 is 74.8% with 80.3% correct
when accepted; at 0.80 it is 59.1% and 85.8%. No threshold separates out-of-domain photos
well: banana, spinach and the synthetic frame score 92-99%. A separate leaf or crop check
would be needed for that.

The 15-point margin never applies while the minimum confidence is 65% or more, because
a top answer of at least 65% leaves at most 35% for the second.
