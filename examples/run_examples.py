"""Run every example scenario and store the outputs under examples/output/.

Usage (from the project root)::

    PYTHONPATH=src python3 examples/run_examples.py

Each scenario gets its own output directory containing the report bundle
(metrics.json, report.md/html, pattern CSV and SVG plots).  A combined
``summary.txt`` with the headline metrics of every scenario is written to
``examples/output/summary.txt``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from antenna_pattern_lab import io, report

EXAMPLES_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = EXAMPLES_DIR / "output"
SCENARIOS = [
    "half_wave_dipole.json",
    "array_steered.json",
    "compare_taper.json",
    "monopole.json",
]


def _fmt(value, template="{:.3f}"):
    return "n/a" if value is None else template.format(value)


def main() -> int:
    summary_lines: list[str] = []
    for filename in SCENARIOS:
        scenario = io.load_scenario(EXAMPLES_DIR / filename)
        outdir = OUTPUT_DIR / io.slugify(scenario["name"])
        result = report.build_report(scenario, outdir)
        print(f"scenario {scenario['name']} -> {outdir}")
        for item in result["analyses"]:
            m = item["metrics"]
            line = (
                f"{item['label']}: D={m['directivity_linear']:.4f} "
                f"({m['directivity_dbi']:.3f} dBi), gain={_fmt(m['gain_dbi'])} dBi, "
                f"HPBW={m['hpbw_deg']:.3f} deg, FNBW={_fmt(m['fnbw_deg'])} deg, "
                f"SLL={_fmt(m['sidelobe_level_db'])} dB, F/B={m['front_to_back_db']:.3f} dB, "
                f"beam={m['beam_direction_deg']:.3f} {m['beam_direction_reference']}"
            )
            print(f"  {line}")
            summary_lines.append(line)
    summary_path = io.write_text(OUTPUT_DIR / "summary.txt", "\n".join(summary_lines) + "\n")
    print(f"summary written to {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
