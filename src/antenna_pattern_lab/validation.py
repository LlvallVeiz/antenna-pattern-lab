"""Textbook validation checks for the antenna models.

Each check compares a computed metric against a standard textbook value
(see ``docs/RESEARCH.md`` for sources) within a stated tolerance.  The
checks are used by the ``validate`` CLI subcommand and by the test suite.
"""

from __future__ import annotations

import math

from . import metrics


def _check(name: str, computed: float, expected: float, tolerance: float) -> dict:
    return {
        "name": name,
        "computed": float(computed),
        "expected": float(expected),
        "tolerance": float(tolerance),
        "passed": bool(abs(computed - expected) <= tolerance),
    }


def run_validation() -> list[dict]:
    """Run all textbook checks and return one dict per check."""
    checks: list[dict] = []

    hertzian = metrics.compute_metrics({"kind": "hertzian"})
    checks.append(
        _check("Hertzian dipole directivity", hertzian["directivity_linear"], 1.5, 0.01)
    )
    checks.append(_check("Hertzian dipole HPBW (deg)", hertzian["hpbw_deg"], 90.0, 1.0))

    half_wave = metrics.compute_metrics({"kind": "dipole", "length_wl": 0.5})
    checks.append(
        _check("Half-wave dipole directivity", half_wave["directivity_linear"], 1.64, 0.02)
    )
    checks.append(
        _check("Half-wave dipole directivity (dBi)", half_wave["directivity_dbi"], 2.15, 0.05)
    )
    checks.append(_check("Half-wave dipole HPBW (deg)", half_wave["hpbw_deg"], 78.0, 1.5))

    monopole = metrics.compute_metrics({"kind": "monopole", "height_wl": 0.25})
    checks.append(
        _check("Quarter-wave monopole directivity", monopole["directivity_linear"], 3.28, 0.05)
    )

    broadside = metrics.compute_metrics(
        {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 0.0, "taper": "uniform"}
    )
    expected_hpbw = math.degrees(0.886 / (8 * 0.5))
    checks.append(
        _check("8-element broadside HPBW (deg)", broadside["hpbw_deg"], expected_hpbw, 1.0)
    )
    checks.append(
        _check("8-element broadside directivity", broadside["directivity_linear"], 8.0, 0.4)
    )
    checks.append(
        _check(
            "Uniform array sidelobe level (dB)",
            broadside["sidelobe_level_db"],
            -13.2,
            1.0,
        )
    )

    steered = metrics.compute_metrics(
        {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 30.0, "taper": "uniform"}
    )
    checks.append(
        _check("Steered array beam direction (deg)", steered["beam_direction_deg"], 30.0, 0.5)
    )

    hann = metrics.compute_metrics(
        {"kind": "array", "elements": 8, "spacing_wl": 0.5, "steer_deg": 0.0, "taper": "hann"}
    )
    checks.append(
        _check(
            "Hann taper sidelobe improvement (dB)",
            broadside["sidelobe_level_db"] - hann["sidelobe_level_db"],
            17.0,
            6.0,
        )
    )
    return checks
