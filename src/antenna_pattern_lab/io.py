"""Scenario loading and data export (CSV/JSON) for antenna-pattern-lab.

Scenario JSON formats
---------------------
Single antenna::

    {"name": "half-wave-dipole",
     "antenna": {"kind": "dipole", "length_wl": 0.5, "efficiency": 0.95}}

Comparison of several configurations::

    {"name": "uniform-vs-hann",
     "compare": [{"label": "uniform-8", "antenna": {...}},
                  {"label": "hann-8", "antenna": {...}}]}
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from . import models


def slugify(text: str) -> str:
    """Turn a label into a filesystem-safe slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", str(text).strip().lower()).strip("-")
    return slug or "antenna"


def load_scenario(path: str | Path) -> dict:
    """Load and validate a scenario JSON file."""
    scenario_path = Path(path)
    with scenario_path.open("r", encoding="utf-8") as handle:
        scenario = json.load(handle)
    if not isinstance(scenario, dict):
        raise ValueError("scenario must be a JSON object")
    configs = scenario_configs(scenario)  # validates antenna configs eagerly
    if not configs:
        raise ValueError("scenario contains no antenna configuration")
    return scenario


def scenario_configs(scenario: dict) -> list[tuple[str, dict]]:
    """Return ``(label, normalised_config)`` pairs for a scenario dict."""
    if "compare" in scenario:
        pairs: list[tuple[str, dict]] = []
        for entry in scenario["compare"]:
            label = str(entry.get("label") or entry.get("name") or "antenna")
            antenna = entry.get("antenna") or entry.get("config")
            if antenna is None:
                raise ValueError(f"compare entry {label!r} has no 'antenna' object")
            pairs.append((label, models.normalize_config(antenna)))
        return pairs
    if "antenna" in scenario:
        label = str(scenario.get("name") or "antenna")
        return [(label, models.normalize_config(scenario["antenna"]))]
    raise ValueError("scenario needs an 'antenna' object or a 'compare' list")


def write_pattern_csv(path: str | Path, cut: dict) -> Path:
    """Write a pattern cut to CSV: angle, field, power, power in dB."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["angle_deg", "field_normalized", "power_normalized", "power_db"])
        for angle, field, power, db in zip(
            cut["angle_deg"], cut["field"], cut["power"], cut["power_db"]
        ):
            writer.writerow([f"{angle:.3f}", f"{field:.6f}", f"{power:.6f}", f"{db:.3f}"])
    return out


def write_json(path: str | Path, payload) -> Path:
    """Write a JSON document with stable formatting."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return out


def write_text(path: str | Path, text: str) -> Path:
    """Write a text document (SVG, Markdown, HTML)."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return out


COMPARISON_COLUMNS = [
    "label",
    "kind",
    "directivity_linear",
    "directivity_dbi",
    "gain_dbi",
    "hpbw_deg",
    "fnbw_deg",
    "sidelobe_level_db",
    "front_to_back_db",
    "beam_direction_deg",
]


def write_comparison_csv(path: str | Path, rows: list[dict]) -> Path:
    """Write a metrics comparison table to CSV (one row per configuration)."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COMPARISON_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    key: ("" if row.get(key) is None else row.get(key))
                    for key in COMPARISON_COLUMNS
                }
            )
    return out
