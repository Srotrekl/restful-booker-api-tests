"""Helpers for loading external test data (JSON, CSV)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_json(filename: str) -> dict | list:
    """Load and parse a JSON file from the fixtures directory."""
    return json.loads((FIXTURES_DIR / filename).read_text(encoding="utf-8"))


def load_csv(filename: str) -> list[dict[str, str]]:
    """Load a CSV file from the fixtures directory and return a list of dicts."""
    with open(FIXTURES_DIR / filename, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
