"""Antenna pattern models: dipoles, monopole over ideal ground, linear arrays.

Angle conventions
-----------------
* Dipoles and the monopole are oriented along the z axis.  Their pattern cut
  uses ``theta`` measured from the +z axis (0 deg at zenith, 90 deg at
  broadside/horizon, 180 deg at nadir).  The pattern is rotationally
  symmetric about z, so it does not depend on the azimuth angle.
* The linear array lies along the x axis.  Its pattern cut uses ``theta``
  measured from broadside (the +z direction in the xz plane), so 0 deg is
  broadside and positive angles tilt toward +x.

All field functions return an unnormalised far-field magnitude factor;
``pattern_cut`` normalises the resulting power pattern to a peak of 1.
"""

from __future__ import annotations

import math

import numpy as np

VALID_KINDS = ("hertzian", "dipole", "monopole", "array")
VALID_TAPERS = ("uniform", "hann")


def normalize_config(config: dict) -> dict:
    """Validate an antenna configuration dict and fill in defaults.

    Raises ``ValueError`` with a clear message for invalid input.
    """
    if not isinstance(config, dict):
        raise ValueError("antenna config must be a JSON object")
    kind = str(config.get("kind", "")).strip().lower()
    if kind == "half-wave":
        kind = "dipole"
        config = {**config, "length_wl": config.get("length_wl", 0.5)}
    if kind not in VALID_KINDS:
        raise ValueError(f"unknown antenna kind {kind!r}; expected one of {VALID_KINDS}")

    out: dict = {"kind": kind}

    efficiency = config.get("efficiency")
    if efficiency is not None:
        efficiency = float(efficiency)
        if not 0.0 < efficiency <= 1.0:
            raise ValueError("efficiency must be in (0, 1]")
        out["efficiency"] = efficiency

    if kind == "dipole":
        length = float(config.get("length_wl", 0.5))
        if length <= 0:
            raise ValueError("length_wl must be positive")
        out["length_wl"] = length
    elif kind == "monopole":
        height = float(config.get("height_wl", 0.25))
        if height <= 0:
            raise ValueError("height_wl must be positive")
        out["height_wl"] = height
    elif kind == "array":
        elements = int(config.get("elements", 8))
        if elements < 2:
            raise ValueError("array needs at least 2 elements")
        spacing = float(config.get("spacing_wl", 0.5))
        if spacing <= 0:
            raise ValueError("spacing_wl must be positive")
        steer = float(config.get("steer_deg", 0.0))
        if not -90.0 <= steer <= 90.0:
            raise ValueError("steer_deg must be within [-90, 90]")
        taper = str(config.get("taper", "uniform")).strip().lower()
        if taper not in VALID_TAPERS:
            raise ValueError(f"unknown taper {taper!r}; expected one of {VALID_TAPERS}")
        if taper == "hann" and elements < 3:
            raise ValueError("hann taper needs at least 3 elements")
        out.update(
            elements=elements, spacing_wl=spacing, steer_deg=steer, taper=taper
        )
    return out


def dipole_field(theta_rad, length_wl: float):
    """Far-field factor of a centre-fed dipole of length ``length_wl``.

    Uses the sinusoidal-current approximation
    ``F(theta) = [cos(a cos theta) - cos(a)] / sin(theta)`` with
    ``a = pi * length_wl`` (i.e. ``kL/2``).  The limit at theta = 0 and
    theta = pi is 0, which is applied where ``sin(theta)`` vanishes.
    """
    theta = np.asarray(theta_rad, dtype=float)
    a = math.pi * float(length_wl)
    sin_t = np.sin(theta)
    numerator = np.cos(a * np.cos(theta)) - math.cos(a)
    field = np.where(np.abs(sin_t) < 1e-12, 0.0, numerator / np.where(np.abs(sin_t) < 1e-12, 1.0, sin_t))
    return field


def hertzian_field(theta_rad):
    """Far-field factor of a Hertzian (electrically short) dipole: sin(theta)."""
    return np.sin(np.asarray(theta_rad, dtype=float))


def monopole_field(theta_rad, height_wl: float):
    """Far-field factor of a monopole over an infinite PEC ground plane.

    By image theory the fields above the plane equal those of a dipole of
    length ``2 * height_wl``; the field below the plane (theta > 90 deg)
    is zero.
    """
    theta = np.asarray(theta_rad, dtype=float)
    field = dipole_field(theta, 2.0 * float(height_wl))
    return np.where(theta <= math.pi / 2.0, field, 0.0)


def taper_weights(elements: int, taper: str) -> np.ndarray:
    """Amplitude weights for a linear array (``uniform`` or ``hann``)."""
    n = int(elements)
    if taper == "uniform":
        return np.ones(n)
    if taper == "hann":
        if n < 3:
            raise ValueError("hann taper needs at least 3 elements")
        idx = np.arange(n)
        return 0.5 * (1.0 - np.cos(2.0 * math.pi * idx / (n - 1)))
    raise ValueError(f"unknown taper {taper!r}")


def progressive_phase_rad(config: dict) -> float:
    """Progressive feed phase beta that steers the array beam to steer_deg."""
    cfg = normalize_config(config)
    return -2.0 * math.pi * cfg["spacing_wl"] * math.sin(math.radians(cfg["steer_deg"]))


def array_factor_from_u(u, config: dict):
    """Normalised complex array factor as a function of direction cosine u.

    ``u`` is the direction cosine along the array axis (x).  The array
    factor is ``sum(w_n exp(j n psi)) / sum(w_n)`` with
    ``psi = 2 pi (d/lambda) u + beta`` and ``beta`` chosen so the main
    beam points at ``steer_deg`` from broadside.
    """
    cfg = normalize_config(config)
    weights = taper_weights(cfg["elements"], cfg["taper"])
    beta = progressive_phase_rad(cfg)
    psi = 2.0 * math.pi * cfg["spacing_wl"] * np.asarray(u, dtype=float) + beta
    af = np.zeros(np.shape(psi), dtype=complex)
    for n, w in enumerate(weights):
        af = af + w * np.exp(1j * n * psi)
    return af / weights.sum()


def array_field(theta_rad, config: dict):
    """Array-factor magnitude versus angle from broadside (isotropic elements)."""
    return np.abs(array_factor_from_u(np.sin(np.asarray(theta_rad, dtype=float)), config))


def field_on_cut(config: dict, theta_rad: np.ndarray) -> np.ndarray:
    kind = config["kind"]
    if kind == "hertzian":
        return np.abs(hertzian_field(theta_rad))
    if kind == "dipole":
        return np.abs(dipole_field(theta_rad, config["length_wl"]))
    if kind == "monopole":
        return np.abs(monopole_field(theta_rad, config["height_wl"]))
    return array_field(theta_rad, config)


def cut_angle_range(config: dict) -> tuple[float, float]:
    """(start, stop) in degrees for the principal pattern cut."""
    if normalize_config(config)["kind"] == "array":
        return -90.0, 90.0
    return 0.0, 180.0


def pattern_cut(config: dict, step_deg: float = 0.05) -> dict:
    """Normalised power pattern on the principal cut.

    Returns a dict with ``angle_deg``, ``field`` (normalised magnitude),
    ``power`` (normalised, peak 1) and ``power_db`` (floored at -120 dB).
    """
    cfg = normalize_config(config)
    if step_deg <= 0:
        raise ValueError("step_deg must be positive")
    start, stop = cut_angle_range(cfg)
    count = int(round((stop - start) / step_deg)) + 1
    angle_deg = np.linspace(start, stop, count)
    field = field_on_cut(cfg, np.radians(angle_deg))
    peak = float(field.max())
    if peak <= 0:
        raise ValueError("pattern has no radiating peak")
    field = field / peak
    power = field**2
    power_db = 10.0 * np.log10(np.maximum(power, 1e-12))
    return {
        "angle_deg": angle_deg,
        "field": field,
        "power": power,
        "power_db": power_db,
    }


def pattern_full_circle(config: dict, step_deg: float = 0.5) -> dict:
    """Normalised power pattern over a full 360 deg circle in the xz plane.

    The circle angle alpha is measured from +z toward +x.  Used for polar
    plots; for the array it shows the front and back intersections of the
    conical beam with the xz plane.
    """
    cfg = normalize_config(config)
    count = int(round(360.0 / step_deg)) + 1
    alpha_deg = np.linspace(0.0, 360.0, count)
    alpha = np.radians(alpha_deg)
    kind = cfg["kind"]
    if kind == "array":
        field = np.abs(array_factor_from_u(np.sin(alpha), cfg))
    elif kind == "monopole":
        theta = np.where(alpha_deg <= 90.0, alpha_deg, 360.0 - alpha_deg)
        field = np.where(
            np.cos(alpha) < 0.0,
            0.0,
            np.abs(dipole_field(np.radians(theta), 2.0 * cfg["height_wl"])),
        )
    else:
        theta = np.where(alpha_deg <= 180.0, alpha_deg, 360.0 - alpha_deg)
        field = field_on_cut(cfg, np.radians(theta))
    peak = float(field.max())
    if peak <= 0:
        raise ValueError("pattern has no radiating peak")
    power = (field / peak) ** 2
    return {
        "angle_deg": alpha_deg,
        "power": power,
        "power_db": 10.0 * np.log10(np.maximum(power, 1e-12)),
    }
