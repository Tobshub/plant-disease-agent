"""Download a small, attributed set of Wikimedia Commons photographs.

Run from the repository root:

    python -m scripts.fetch_licensed_photos

The script resizes each file to a long edge of 512 pixels and writes JPEG
copies plus ``data/test_images/licensed/sources.json`` and ``SOURCES.md``.
"""

from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image

from scripts.photo_catalog import NOT_FOUND, PHOTOS

USER_AGENT = "PlantDiseaseAgent/0.1 (offline hackathon demo; local test images)"
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "test_images" / "licensed" / "originals"
MAX_EDGE = 512
JPEG_QUALITY = 75
ALLOWED_LICENSE_PREFIXES = (
    "cc0",
    "cc by",
    "public domain",
    "pd",
)


def _strip_html(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    text = " ".join(html.unescape(text).split())
    if len(text) > 180:
        text = text.split(". ")[0].strip(" .")
    return text[:180]


def _api(params: dict[str, str]) -> dict:
    query = urllib.parse.urlencode({"format": "json", **params})
    request = urllib.request.Request(
        "https://commons.wikimedia.org/w/api.php?" + query,
        headers={"User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def _license_is_open(name: str) -> bool:
    lowered = name.lower()
    if any(
        token in lowered for token in ("nc", "nd", "noncommercial", "no derivatives")
    ):
        return False
    return lowered.startswith(ALLOWED_LICENSE_PREFIXES) or "public domain" in lowered


def _page_url(title: str) -> str:
    slug = title.removeprefix("File:").replace(" ", "_")
    return "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(slug)


def fetch_metadata(titles: list[str]) -> dict[str, dict]:
    payload = _api(
        {
            "action": "query",
            "prop": "imageinfo",
            "titles": "|".join(titles),
            "iiprop": "url|mime|size|extmetadata",
            "iiurlwidth": "640",
        }
    )
    found: dict[str, dict] = {}
    for page in payload["query"]["pages"].values():
        if "imageinfo" not in page:
            continue
        found[page["title"]] = page
    return found


def _save_jpeg(raw: bytes, destination: Path) -> tuple[int, int]:
    image = Image.open(BytesIO(raw)).convert("RGB")
    image.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    return image.size


def download() -> list[dict]:
    pages = fetch_metadata([str(item["title"]) for item in PHOTOS])
    records: list[dict] = []
    for item in PHOTOS:
        title = str(item["title"])
        page = pages.get(title)
        if page is None:
            raise RuntimeError(f"Commons has no file {title}")
        info = page["imageinfo"][0]
        meta = info.get("extmetadata") or {}
        license_name = _strip_html(
            (meta.get("LicenseShortName") or {}).get("value", "")
        )
        if not _license_is_open(license_name):
            raise RuntimeError(
                f"{title} has a license that is not open enough: {license_name}"
            )
        thumb = info.get("thumburl") or info["url"]
        request = urllib.request.Request(thumb, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read()
        destination = OUT_DIR / f"{item['id']}.jpg"
        width, height = _save_jpeg(raw, destination)
        records.append(
            {
                "id": item["id"],
                "file": destination.relative_to(ROOT).as_posix(),
                "role": item["role"],
                "expected_label": item["expected_label"],
                "checklist": item["checklist"],
                "note": item["note"],
                "commons_title": title,
                "source_url": _page_url(title),
                "author": _strip_html((meta.get("Artist") or {}).get("value", "")),
                "license": license_name,
                "license_url": _strip_html(
                    (meta.get("LicenseUrl") or {}).get("value", "")
                ),
                "saved_width": width,
                "saved_height": height,
            }
        )
        print(f"saved {destination.name} {width}x{height} {license_name}")
    return records


def write_manifest(records: list[dict]) -> None:
    folder = OUT_DIR.parent
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sources.json").write_text(
        json.dumps(records, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Licensed test photographs",
        "",
        "These files were downloaded from Wikimedia Commons, resized to a long",
        "edge of 512 pixels, and saved as JPEG. They are internet photographs,",
        "not phone shots taken for this project. Degraded copies are produced",
        "by `scripts/make_degraded_images.py` and are derivative works of the",
        "same sources.",
        "",
        "Classes with no usable openly licensed leaf photograph:",
        "",
    ]
    lines.extend(f"- {item}" for item in NOT_FOUND)
    lines.extend(
        ["", "| Id | Author | License | Source |", "| --- | --- | --- | --- |"]
    )
    for record in records:
        lines.append(
            f"| `{record['id']}` | {record['author']} | {record['license']} | {record['source_url']} |"
        )
    lines.append("")
    (folder / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    records = download()
    write_manifest(records)
    print(f"Wrote {len(records)} photographs to {OUT_DIR}")


if __name__ == "__main__":
    main()
