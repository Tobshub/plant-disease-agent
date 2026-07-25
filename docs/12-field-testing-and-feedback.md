# Phase 12: Field Testing and Feedback

## Purpose

Measure performance on real phone-camera images, not only curated dataset images.

## External test set

Collect 50–200 images covering:

- natural lighting;
- cluttered backgrounds;
- multiple leaves;
- partial leaves;
- blur;
- unsupported crops;
- healthy plants;
- insect damage;
- physical damage;
- non-leaf objects.

Do not train on these images.

## Priority

Test cassava heavily because evaluation showed within-cassava confusion.

## Local logs

Record:

- timestamp;
- predicted label;
- confidence;
- top-three predictions;
- inference time;
- status;
- feedback.

Do not store source images unless explicitly enabled.

## Feedback controls

```text
Was this result useful?

[Correct] [Incorrect] [Not sure]
```

## Threshold calibration

Tune:

```text
confidence threshold
top-two margin threshold
```

Starting values:

```text
0.65 confidence
0.15 margin
```

## Creates

```text
field_test_results.csv
feedback.jsonl or SQLite database
threshold_report.json
prototype_evaluation_report.md
```

## Handoff

Field results inform threshold changes, retraining, UI improvements, and future unknown-image detection.
