# Phase 3: Class Selection

## Needs

- `artifacts/inspection/class_counts.csv`
- `artifacts/inspection/plant_counts.csv`

## Selection rules

Prefer classes that:

- have at least 500 images;
- include a healthy class for each crop;
- have multiple sources where possible;
- use clear condition names;
- are relevant to target users.

Avoid ambiguous labels such as `lm`, `mit`, `n`, and `n_k`.

## Final prototype classes

Create `data/selected_classes.json`:

```python
import json
from pathlib import Path

selected_classes = [
    "cassava___healthy",
    "cassava___mosaic_virus",
    "cassava___green_mottle",
    "cassava___brown_streak",
    "cassava___bacterial_blight",
    "corn___healthy",
    "corn___rust",
    "corn___northern_leaf_blight",
    "corn___gray_leaf_spot",
    "pepper___healthy",
    "pepper___bacterial_spot",
    "tomato___healthy",
    "tomato___late_blight",
]

output = {
    "selected_plants": ["cassava", "corn", "pepper", "tomato"],
    "selected_classes": selected_classes,
}

Path("data").mkdir(exist_ok=True)
Path("data/selected_classes.json").write_text(
    json.dumps(output, indent=2)
)
```

## Validate

```python
import json
import pandas as pd

config = json.load(open("data/selected_classes.json"))
counts = pd.read_csv("artifacts/inspection/class_counts.csv")

selected = counts[counts["label"].isin(config["selected_classes"])]
display(selected.sort_values("count", ascending=False))

print("Classes:", len(selected))
print("Images:", selected["count"].sum())
print("Smallest:", selected["count"].min())
print("Largest:", selected["count"].max())
```

Observed before capping:

```text
13 classes
31,725 images
Smallest: 688
Largest: 12,476
```

Potato was excluded because `potato___healthy` had only 154 images.

## Creates

```text
data/selected_classes.json
```

## Handoff

Dataset preparation reads this file. Its class order also controls model outputs, knowledge-base coverage, and UI support.
