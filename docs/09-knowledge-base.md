# Phase 9: Offline Knowledge Base

## Purpose

Attach reviewed symptoms and next steps to predictions without an LLM or internet access.

## Needs

- `models/labels.json`
- `data/disease_info.json`
- `app/knowledge_base.py`

## Coverage rule

Every model label must have exactly one knowledge entry.

## Entry format

```json
{
  "tomato___late_blight": {
    "plant": "Tomato",
    "condition": "Late Blight",
    "summary": "A disease associated with dark, water-soaked lesions.",
    "common_signs": [
      "Dark irregular lesions",
      "Rapid browning in humid conditions"
    ],
    "recommended_actions": [
      "Avoid wetting leaves",
      "Remove severely affected material",
      "Clean tools after handling",
      "Seek local agricultural advice"
    ],
    "disclaimer": "Image-based identification may be incorrect."
  }
}
```

## Guidance rules

- Use cautious language.
- Do not provide unreviewed pesticide dosages.
- Do not present image classification as confirmed diagnosis.
- Encourage agricultural extension or professional advice.
- Keep all content local and versioned.

## Creates

```text
data/disease_info.json
app/knowledge_base.py
tests/test_knowledge_base.py
```

## Interaction

Inference returns a label. The knowledge base looks it up and enriches the result. Uncertain predictions should not display class-specific actions as confirmed guidance.

## Handoff

The enriched prediction is rendered by the interface.
