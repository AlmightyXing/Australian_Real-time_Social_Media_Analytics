import json
from pathlib import Path
from typing import Any


class SampleDataRepository:
    """Read local sample posts so backend development can track the current ES scenario."""

    def __init__(self) -> None:
        self._data_file = Path(__file__).resolve().parents[4] / "data" / "sample_posts.json"

    def load_posts(self) -> list[dict[str, Any]]:
        with self._data_file.open("r", encoding="utf-8") as handle:
            return json.load(handle)

