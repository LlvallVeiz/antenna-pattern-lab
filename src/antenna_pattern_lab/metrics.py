"""Pattern metrics: beamwidths, directivity, gain, sidelobes, front-to-back.

Directivity is computed by numerical integration of the normalised power
pattern over the full sphere:

* rotationally symmetric patterns (dipoles, monopole):
  ``D = 2 * Umax / integral(U(theta) sin(theta) d theta)``;
* linear arrays of isotropic elements: the array factor depends on the
  direction cosine ``u = sin(theta) cos(phi)`` along the array axis, and
  the double integral over the sphere is evaluated on a theta/phi grid.

Beamwidths and sidelobe level are measured on the principal pattern cut
with linear interpolation between samples.
"""

from __future__ import annotations

import math

import numpy as np

from . import models

_POWER_FLOOR = 1e-12


def _crossing(x0: float, y0: float, x1: float, y1: float, target: float) -> float:
    """Linear-interpolated x where the segment (x0,y0)-(x1,y1) hits target."""
    if y1 == y0:
        return x0
    return x0 + (target - y0) * (x1 - x0) / (y1 - y0)


def half_power_beamwidth(angle_deg: np.ndarray, power: np.ndarray) -> float:
    """Angle between the two half-power (-3 dB) points around the peak."""
    peak_idx = int(np.argmax(power))
    target = 0.5 * float(power[peak_idx])

    left = float(angle_deg[0])
    for i in range(peak_idx - 1, -1, -1):
        if power[i] <= target:
            left = _crossing(angle_deg[i], power[i], angle_deg[i + 1], power[i + 1], target)
            break

    right = float(angle_deg[-1])
    for i in range(peak_idx + 1, len(power)):
        if power[i] <= target:
            right = _crossing(angle_deg[i - 1], power[i - 1], angle_deg[i], power[i], target)
            break

    return float(right - left)


def first_nulls(angle_deg: np.ndarray, power: np.ndarray) -> tuple[float | None, float | None]:
    """Angles of the first pattern nulls either side of the main peak."""
    peak_idx = int(np.argmax(power))
    peak = float(power[peak_idx])

    left: float | None = None
    for i in range(peak_idx - 1, 0, -1):
        if power[i] <= 1e-9 * peak:
            left = float(angle_deg[i])
            break
        if power[i] <= power[i + 1] and power[i] < power[i - 1]:
            left = float(angle_deg[i])
            break
    if left is None and power[0] <= 1e-6 * peak:
        left = float(angle_deg[0])

    right: float | None = None
    for i in range(peak_idx + 1, len(power) - 1):
        if power[i] <= 1e-9 * peak:
            right = float(angle_deg[i])
            break
        if power[i] <= power[i - 1] and power[i] < power[i + 1]:
            right = float(angle_deg[i])
            break
    if right is None and power[-1] <= 1e-6 * peak:
        right = float(angle_deg[-1])

    return left, right


def sidelobe_level_db(angle_deg: np.ndarray, power: np.ndarray) -> float | None:
    """Highest sidelobe outside the first nulls, in dB below the peak.

    Returns ``None`` when the cut has no sidelobe region (e.g. a dipole).
    """
    left, right = first_nulls(angle_deg, power)
    if left is None or right is None:
        return None
    outside = (angle_deg < left) | (angle_deg > right)
    if not np.any(outside):
        return None
    peak = float(power.max())
    side = float(power[outside].max())
    if side <= 0:
        return None
    return float(10.0 * math.log10(side / peak))


def directivity_rotational(config: dict) -> float:
    """Directivity of a rotationally symmetric pattern by theta integration."""
    theta = np.linspace(0.0, math.pi, 18001)
    field = models.field_on_cut(models.normalize_config(config), theta)
    power = field**2
    integral = float(np.trapz(power * np.sin(theta), theta))
    return float(2.0 * power.max() / integral)


def directivity_array(config: dict) -> float:
    """Directivity of an isotropic-element linear array by sphere integration."""
    cfg = models.normalize_config(config)
    theta = np.linspace(0.0, math.pi, 721)
    phi = np.linspace(0.0, 2.0 * math.pi, 721)
    u = np.outer(np.sin(theta), np.cos(phi))
    af = models.array_factor_from_u(u, cfg)
    power = np.abs(af) ** 2
    inner = np.trapz(power, phi, axis=1)
    integral = float(np.trapz(inner * np.sin(theta), theta))
    # The normalised array factor peaks at exactly 1 (psi = 0), so the
    # numerator uses the theoretical peak rather than the grid maximum.
    return float(4.0 * math.pi / integral)


def directivity(config: dict) -> float:
    """Directivity (linear) for any supported antenna configuration."""
    cfg = models.normalize_config(config)
    if cfg["kind"] == "array":
        return directivity_array(cfg)
    return directivity_rotational(cfg)


def front_to_back_db(config: dict, cut: dict) -> float:
    """Ratio of peak power to power in the exactly opposite direction (dB)."""
    cfg = models.normalize_config(config)
    if cfg["kind"] == "array":
        alpha_back = math.radians(cfg["steer_deg"]) + math.pi
        back = float(np.abs(models.array_factor_from_u(math.sin(alpha_back), cfg)) ** 2)
        return float(10.0 * math.log10(1.0 / max(back, _POWER_FLOOR)))
    # Rotationally symmetric patterns: the opposite of the beam direction
    # (theta_beam, phi=0) is (pi - theta_beam, phi=pi), whose power depends
    # only on pi - theta_beam.
    peak_idx = int(np.argmax(cut["power"]))
    theta_beam = math.radians(float(cut["angle_deg"][peak_idx]))
    back_field = float(models.field_on_cut(cfg, np.array([math.pi - theta_beam]))[0])
    front_field = float(models.field_on_cut(cfg, np.array([theta_beam]))[0])
    back = back_field**2
    front = front_field**2
    return float(10.0 * math.log10(front / max(back, _POWER_FLOOR)))


def compute_metrics(config: dict, step_deg: float = 0.02) -> dict:
    """All headline metrics for one antenna configuration (JSON-friendly)."""
    cfg = models.normalize_config(config)
    cut = models.pattern_cut(cfg, step_deg=step_deg)
    angle = cut["angle_deg"]
    power = cut["power"]

    d_linear = directivity(cfg)
    d_dbi = 10.0 * math.log10(d_linear)
    gain_dbi = None
    if "efficiency" in cfg:
        gain_dbi = d_dbi + 10.0 * math.log10(cfg["efficiency"])

    left_null, right_null = first_nulls(angle, power)
    fnbw = None
    if left_null is not None and right_null is not None:
        fnbw = float(right_null - left_null)

    beam_idx = int(np.argmax(power))
    reference = "deg from broadside" if cfg["kind"] == "array" else "deg from antenna axis"

    return {
        "kind": cfg["kind"],
        "config": cfg,
        "directivity_linear": float(d_linear),
        "directivity_dbi": float(d_dbi),
        "gain_dbi": None if gain_dbi is None else float(gain_dbi),
        "hpbw_deg": float(half_power_beamwidth(angle, power)),
        "fnbw_deg": fnbw,
        "sidelobe_level_db": sidelobe_level_db(angle, power),
        "front_to_back_db": float(front_to_back_db(cfg, cut)),
        "beam_direction_deg": float(angle[beam_idx]),
        "beam_direction_reference": reference,
    }
