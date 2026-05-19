"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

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

