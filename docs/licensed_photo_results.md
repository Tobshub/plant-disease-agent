# Licensed photo evaluation

Internet photographs from Wikimedia Commons, plus degraded copies made
by `scripts/make_degraded_images.py`. These are not phone shots.
Quality rejection stops the pipeline before the model runs.

Brightness is rejected at a mean of 215 or above.
Frames with a green-leaf pixel share below 0.05
are rejected before inference. Laplacian blur stays at 40 because a
sharp corn close-up in this set measures only about 64.

## Summary

- In-domain leaf originals with an exact trained class: 10
- Accepted and correct top-1: 7
- Expected class in top-3 (including correct accepted top-1): 10
- Severe degraded copies: 147; quality-rejected: 133
- Out-of-domain originals: 9; wrongly accepted: 3

Severe degradations are Gaussian radius 8 and 16, motion length 35,
18% brightness, 2.4x exposure, low contrast, and a 40-pixel thumbnail.
A mild Gaussian radius of 3 and 45% brightness are reported in the table
but are not counted as failures when they still pass.

## Originals

| Image | Quality | Status | Top-3 | Expected | Result | Green |
| --- | --- | --- | --- | --- | --- | --- |
| `cassava_healthy` | pass | uncertain | cassava___healthy 64.0%; cassava___brown_streak 32.8%; tomato___healthy 2.0% | cassava___healthy | expected_in_top3/uncertain | 0.68 |
| `cassava_mosaic` | pass | uncertain | cassava___healthy 59.5%; cassava___mosaic_virus 35.6%; cassava___brown_streak 4.8% | cassava___mosaic_virus | expected_in_top3/uncertain | 0.09 |
| `cassava_brown_streak` | pass | uncertain | cassava___healthy 49.6%; cassava___bacterial_blight 25.2%; cassava___brown_streak 13.1% | cassava___brown_streak | expected_in_top3/uncertain | 0.46 |
| `corn_healthy` | pass | accepted | corn___healthy 100.0%; corn___rust 0.0%; cassava___healthy 0.0% | corn___healthy | accepted_correct_top1 | 0.98 |
| `corn_rust` | pass | accepted | corn___rust 100.0%; corn___northern_leaf_blight 0.0%; corn___gray_leaf_spot 0.0% | corn___rust | accepted_correct_top1 | 0.56 |
| `corn_northern_leaf_blight` | pass | accepted | corn___northern_leaf_blight 98.6%; corn___rust 1.0%; corn___gray_leaf_spot 0.3% | corn___northern_leaf_blight | accepted_correct_top1 | 0.47 |
| `corn_gray_leaf_spot` | pass | accepted | corn___gray_leaf_spot 97.9%; corn___rust 1.8%; corn___northern_leaf_blight 0.2% | corn___gray_leaf_spot | accepted_correct_top1 | 0.30 |
| `pepper_healthy` | pass | accepted | pepper___healthy 100.0%; corn___healthy 0.0%; pepper___bacterial_spot 0.0% | pepper___healthy | accepted_correct_top1 | 0.81 |
| `pepper_bacterial_spot` | pass | accepted | pepper___bacterial_spot 100.0%; cassava___green_mottle 0.0%; tomato___late_blight 0.0% | pepper___bacterial_spot | accepted_correct_top1 | 0.57 |
| `tomato_healthy` | pass | accepted | tomato___healthy 100.0%; tomato___late_blight 0.0%; pepper___healthy 0.0% | tomato___healthy | accepted_correct_top1 | 0.95 |
| `tomato_early_blight` | pass | accepted | tomato___late_blight 88.8%; tomato___healthy 6.7%; corn___gray_leaf_spot 3.0% | — | untrained_condition/accepted | 0.95 |
| `tomato_late_blight_fruit` | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | tomato___late_blight | quality_rejected | 0.00 |
| `ood_hand` | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | — | quality_rejected | 0.00 |
| `ood_face` | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | — | quality_rejected | 0.00 |
| `ood_soil` | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | — | quality_rejected | 0.02 |
| `ood_paper` | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | — | quality_rejected | 0.00 |
| `ood_chair` | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | — | quality_rejected | 0.00 |
| `ood_rose` | pass | uncertain | tomato___healthy 51.1%; pepper___bacterial_spot 28.1%; pepper___healthy 8.9% | — | uncertain | 0.48 |
| `ood_banana` | pass | accepted | corn___healthy 100.0%; pepper___healthy 0.0%; cassava___healthy 0.0% | — | wrongly_accepted | 0.86 |
| `ood_spinach` | pass | accepted | pepper___healthy 84.4%; pepper___bacterial_spot 13.4%; tomato___healthy 2.2% | — | wrongly_accepted | 0.70 |
| `ood_mixed` | pass | accepted | pepper___bacterial_spot 74.8%; tomato___healthy 12.8%; cassava___mosaic_virus 4.9% | — | wrongly_accepted | 0.88 |

## Degraded copies

| Image | Variant | Quality | Status | Top-3 | Result |
| --- | --- | --- | --- | --- | --- |
| `cassava_healthy` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | dark_0.45 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_healthy` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | gauss_r16 | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | motion_15 | pass | accepted | cassava___brown_streak 79.8%; cassava___healthy 13.8%; cassava___bacterial_blight 4.3% | miss/accepted |
| `cassava_mosaic` | motion_35 | pass | accepted | corn___gray_leaf_spot 97.6%; cassava___brown_streak 0.9%; tomato___healthy 0.7% | miss/accepted |
| `cassava_mosaic` | dark_0.45 | pass | accepted | cassava___healthy 66.5%; cassava___brown_streak 31.5%; cassava___mosaic_virus 1.8% | expected_in_top3/accepted |
| `cassava_mosaic` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `cassava_mosaic` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | motion_15 | pass | accepted | corn___gray_leaf_spot 83.9%; corn___northern_leaf_blight 14.9%; corn___healthy 1.0% | miss/accepted |
| `cassava_brown_streak` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | dark_0.45 | pass | accepted | cassava___bacterial_blight 73.6%; cassava___healthy 10.8%; cassava___mosaic_virus 7.1% | miss/accepted |
| `cassava_brown_streak` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `cassava_brown_streak` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `corn_healthy` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | dark_0.45 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_healthy` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `corn_rust` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | dark_0.45 | pass | accepted | corn___rust 100.0%; corn___northern_leaf_blight 0.0%; corn___gray_leaf_spot 0.0% | accepted_correct_top1 |
| `corn_rust` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | over_2.4 | pass | accepted | corn___rust 98.6%; tomato___late_blight 0.5%; pepper___healthy 0.4% | accepted_correct_top1 |
| `corn_rust` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_rust` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `corn_northern_leaf_blight` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_northern_leaf_blight` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_northern_leaf_blight` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_northern_leaf_blight` | motion_15 | pass | accepted | corn___northern_leaf_blight 77.8%; cassava___green_mottle 9.0%; tomato___healthy 3.8% | accepted_correct_top1 |
| `corn_northern_leaf_blight` | motion_35 | pass | accepted | corn___northern_leaf_blight 91.2%; corn___rust 3.3%; corn___gray_leaf_spot 2.2% | accepted_correct_top1 |
| `corn_northern_leaf_blight` | dark_0.45 | pass | accepted | corn___northern_leaf_blight 96.6%; corn___rust 2.7%; corn___gray_leaf_spot 0.3% | accepted_correct_top1 |
| `corn_northern_leaf_blight` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_northern_leaf_blight` | over_2.4 | pass | uncertain | tomato___healthy 44.9%; corn___northern_leaf_blight 41.5%; corn___rust 3.3% | expected_in_top3/uncertain |
| `corn_northern_leaf_blight` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_northern_leaf_blight` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | dark_0.45 | pass | accepted | corn___gray_leaf_spot 68.5%; corn___northern_leaf_blight 21.4%; corn___rust 10.2% | accepted_correct_top1 |
| `corn_gray_leaf_spot` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | over_2.4 | pass | uncertain | corn___northern_leaf_blight 27.3%; corn___gray_leaf_spot 24.3%; cassava___bacterial_blight 13.3% | expected_in_top3/uncertain |
| `corn_gray_leaf_spot` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `corn_gray_leaf_spot` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | dark_0.45 | pass | accepted | pepper___healthy 71.2%; cassava___brown_streak 28.2%; cassava___healthy 0.6% | accepted_correct_top1 |
| `pepper_healthy` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | over_2.4 | pass | accepted | pepper___healthy 98.3%; corn___healthy 1.6%; cassava___healthy 0.0% | accepted_correct_top1 |
| `pepper_healthy` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_healthy` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | dark_0.45 | pass | accepted | pepper___bacterial_spot 97.3%; cassava___green_mottle 2.5%; tomato___late_blight 0.1% | accepted_correct_top1 |
| `pepper_bacterial_spot` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | over_2.4 | pass | accepted | pepper___bacterial_spot 99.5%; tomato___late_blight 0.4%; cassava___green_mottle 0.1% | accepted_correct_top1 |
| `pepper_bacterial_spot` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `pepper_bacterial_spot` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | motion_15 | pass | accepted | tomato___healthy 90.8%; corn___healthy 5.6%; tomato___late_blight 2.9% | accepted_correct_top1 |
| `tomato_healthy` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | dark_0.45 | pass | accepted | tomato___healthy 96.0%; tomato___late_blight 3.7%; corn___healthy 0.1% | accepted_correct_top1 |
| `tomato_healthy` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | over_2.4 | pass | accepted | tomato___healthy 81.4%; tomato___late_blight 15.7%; corn___rust 0.7% | accepted_correct_top1 |
| `tomato_healthy` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_healthy` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | dark_0.45 | pass | uncertain | pepper___bacterial_spot 30.7%; tomato___late_blight 27.3%; cassava___bacterial_blight 14.5% | untrained_condition/uncertain |
| `tomato_early_blight` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | over_2.4 | pass | accepted | tomato___late_blight 79.7%; tomato___healthy 18.4%; corn___gray_leaf_spot 1.2% | untrained_condition/accepted |
| `tomato_early_blight` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `tomato_early_blight` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | dark_0.45 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | over_2.4 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `tomato_late_blight_fruit` | tiny_40 | Image is too small (40x40px). Use at least 64x64px.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | motion_15 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | dark_0.45 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_hand` | tiny_40 | Image is too small (40x40px). Use at least 64x64px.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | motion_15 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | motion_35 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | dark_0.45 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | over_2.4 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_face` | tiny_40 | Image is too small (40x40px). Use at least 64x64px.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | gauss_r16 | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | motion_15 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | motion_35 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | dark_0.45 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_soil` | tiny_40 | Image is too small (40x40px). Use at least 64x64px.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | motion_15 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | motion_35 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | dark_0.45 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | dark_0.18 | Image has very low contrast. Retake with clearer lighting on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_paper` | tiny_40 | Image is too small (40x40px). Use at least 64x64px.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | motion_15 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | dark_0.45 | Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | dark_0.18 | Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_chair` | tiny_40 | Image is too small (40x40px). Use at least 64x64px.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | dark_0.45 | pass | accepted | tomato___healthy 69.7%; pepper___bacterial_spot 24.8%; tomato___late_blight 2.5% | wrongly_accepted |
| `ood_rose` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | over_2.4 | pass | uncertain | cassava___brown_streak 43.9%; tomato___healthy 32.5%; cassava___healthy 11.7% | uncertain |
| `ood_rose` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_rose` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `ood_banana` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | motion_15 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | motion_35 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | dark_0.45 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | over_2.4 | pass | accepted | pepper___healthy 89.8%; corn___healthy 6.3%; cassava___healthy 2.4% | wrongly_accepted |
| `ood_banana` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_banana` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `ood_spinach` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_spinach` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_spinach` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_spinach` | motion_15 | pass | accepted | pepper___healthy 92.5%; pepper___bacterial_spot 6.4%; tomato___late_blight 0.8% | wrongly_accepted |
| `ood_spinach` | motion_35 | pass | accepted | pepper___healthy 80.7%; corn___healthy 9.3%; pepper___bacterial_spot 7.5% | wrongly_accepted |
| `ood_spinach` | dark_0.45 | pass | uncertain | pepper___healthy 60.6%; pepper___bacterial_spot 31.8%; tomato___healthy 7.5% | uncertain |
| `ood_spinach` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_spinach` | over_2.4 | Image is almost completely bright/washed out. Reduce glare or exposure. | quality_rejected |  | quality_rejected |
| `ood_spinach` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_spinach` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
| `ood_mixed` | gauss_r3 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_mixed` | gauss_r8 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_mixed` | gauss_r16 | Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_mixed` | motion_15 | pass | uncertain | corn___northern_leaf_blight 31.9%; corn___rust 26.4%; cassava___mosaic_virus 10.2% | uncertain |
| `ood_mixed` | motion_35 | pass | accepted | corn___gray_leaf_spot 94.6%; corn___northern_leaf_blight 3.5%; corn___rust 1.0% | wrongly_accepted |
| `ood_mixed` | dark_0.45 | pass | accepted | pepper___bacterial_spot 87.6%; tomato___late_blight 8.8%; tomato___healthy 2.3% | wrongly_accepted |
| `ood_mixed` | dark_0.18 | Image is almost completely dark. Retake the photo in better light.; Image has very low contrast. Retake with clearer lighting on the leaf.; Very little of this photo looks like a green leaf. Photograph a cassava, corn, pepper, or tomato leaf. | quality_rejected |  | quality_rejected |
| `ood_mixed` | over_2.4 | pass | uncertain | pepper___bacterial_spot 39.2%; cassava___healthy 23.9%; tomato___healthy 21.8% | uncertain |
| `ood_mixed` | low_contrast | Image has very low contrast. Retake with clearer lighting on the leaf.; Image appears too blurry. Hold the camera steady and focus on the leaf. | quality_rejected |  | quality_rejected |
| `ood_mixed` | tiny_40 | Image is too small (40x40px). Use at least 64x64px. | quality_rejected |  | quality_rejected |
