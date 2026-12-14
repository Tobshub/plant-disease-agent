import json
from pathlib import Path


def test_every_licensed_photo_is_attributed() -> None:
    records = json.loads(
        Path("data/test_images/licensed/sources.json").read_text(encoding="utf-8")
    )
    assert len(records) >= 20
    for record in records:
        assert record["author"]
        assert record["license"]
        assert "NC" not in record["license"].upper()
        assert record["source_url"].startswith(
            "https://commons.wikimedia.org/wiki/File:"
        )
        assert Path(record["file"]).is_file()
        assert len(record["author"]) < 200
