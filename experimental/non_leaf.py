"""Scaffold for a future leaf / non-leaf gate.

Quality checks and confidence thresholds are the hackathon behavior. This
module is not imported by the offline application and does not ship a model.
"""

from __future__ import annotations


def detect_leaf(image: object) -> bool:
    """Return whether an image appears to be a single supported leaf.

    Not implemented. Do not train this gate unless a later decision says so.
    """
    del image
    raise NotImplementedError(
        "A leaf/non-leaf detector is not part of this prototype. "
        "Use image-quality checks and the uncertain/ambiguous states."
    )
