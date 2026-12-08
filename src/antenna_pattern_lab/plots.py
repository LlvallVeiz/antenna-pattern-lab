"""SVG radiation-pattern plots generated without any plotting library.

Two plot types are produced as standalone SVG documents:

* :func:`polar_svg` -- normalised power pattern in dB on a polar grid,
  angle measured from +z (top) toward +x, radius mapped linearly in dB
  between ``floor_db`` and 0 dB;
* :func:`cartesian_svg` -- power in dB versus cut angle on a rectangular
  grid with labelled axes.
"""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

import numpy as np

_PATTERN_COLOR = "#1d4ed8"
_GRID_COLOR = "#cbd5e1"
_AXIS_COLOR = "#64748b"
_TEXT_COLOR = "#0f172a"


def _fmt(value: float) -> str:
    return f"{value:.2f}"


def polar_svg(angle_deg, power_db, title: str, floor_db: float = -40.0, size: int = 640) -> str:
    """Polar plot of a full-circle power pattern (dB)."""
    angle = np.asarray(angle_deg, dtype=float)
    db = np.clip(np.asarray(power_db, dtype=float), floor_db, 0.0)
    centre = size / 2.0
    radius = size / 2.0 - 70.0

    def point(alpha_deg: float, level_db: float) -> tuple[float, float]:
        r = radius * (level_db - floor_db) / (0.0 - floor_db)
        a = math.radians(alpha_deg)
        return centre + r * math.sin(a), centre - r * math.cos(a)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 {size} {size}" role="img">',
        f"<title>{escape(title)}</title>",
        f'<rect width="{size}" height="{size}" fill="white"/>',
        f'<text x="{_fmt(centre)}" y="28" text-anchor="middle" '
        f'font-family="sans-serif" font-size="16" fill="{_TEXT_COLOR}">{escape(title)}</text>',
    ]

    # dB grid circles with labels along the +z spoke.
    level = 0.0
    while level >= floor_db:
        r = radius * (level - floor_db) / (0.0 - floor_db)
        parts.append(
            f'<circle cx="{_fmt(centre)}" cy="{_fmt(centre)}" r="{_fmt(r)}" '
            f'fill="none" stroke="{_GRID_COLOR}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{_fmt(centre + 4)}" y="{_fmt(centre - r - 3)}" '
            f'font-family="sans-serif" font-size="10" fill="{_AXIS_COLOR}">{level:.0f} dB</text>'
        )
        level -= 10.0

    # Angle spokes every 30 degrees with labels.
    for spoke in range(0, 360, 30):
        x, y = point(float(spoke), 0.0)
        parts.append(
            f'<line x1="{_fmt(centre)}" y1="{_fmt(centre)}" x2="{_fmt(x)}" y2="{_fmt(y)}" '
            f'stroke="{_GRID_COLOR}" stroke-width="1"/>'
        )
        lx, ly = point(float(spoke), 0.0)
        a = math.radians(spoke)
        lx += 18.0 * math.sin(a)
        ly -= 18.0 * math.cos(a)
        parts.append(
            f'<text x="{_fmt(lx)}" y="{_fmt(ly + 3)}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="10" fill="{_AXIS_COLOR}">{spoke}°</text>'
        )

    points = " ".join(
        f"{_fmt(x)},{_fmt(y)}" for x, y in (point(float(a), float(d)) for a, d in zip(angle, db))
    )
    parts.append(
        f'<polyline points="{points}" fill="none" stroke="{_PATTERN_COLOR}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="{_fmt(centre)}" y="{size - 12}" text-anchor="middle" '
        f'font-family="sans-serif" font-size="11" fill="{_AXIS_COLOR}">'
        f"angle from +z axis, radius = normalised power (dB), floor {floor_db:.0f} dB</text>"
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def cartesian_svg(
    angle_deg,
    power_db,
    title: str,
    xlabel: str,
    floor_db: float = -40.0,
    width: int = 800,
    height: int = 480,
) -> str:
    """Cartesian plot of power (dB) versus cut angle (degrees)."""
    angle = np.asarray(angle_deg, dtype=float)
    db = np.clip(np.asarray(power_db, dtype=float), floor_db, 0.0)
    left, right, top, bottom = 70.0, width - 30.0, 50.0, height - 60.0
    x_min, x_max = float(angle.min()), float(angle.max())

    def x_of(value: float) -> float:
        return left + (value - x_min) / (x_max - x_min) * (right - left)

    def y_of(level_db: float) -> float:
        return top + (0.0 - level_db) / (0.0 - floor_db) * (bottom - top)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">',
        f"<title>{escape(title)}</title>",
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<text x="{_fmt(width / 2.0)}" y="28" text-anchor="middle" '
        f'font-family="sans-serif" font-size="16" fill="{_TEXT_COLOR}">{escape(title)}</text>',
    ]

    level = 0.0
    while level >= floor_db:
        y = y_of(level)
        parts.append(
            f'<line x1="{_fmt(left)}" y1="{_fmt(y)}" x2="{_fmt(right)}" y2="{_fmt(y)}" '
            f'stroke="{_GRID_COLOR}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{_fmt(left - 8)}" y="{_fmt(y + 3)}" text-anchor="end" '
            f'font-family="sans-serif" font-size="10" fill="{_AXIS_COLOR}">{level:.0f}</text>'
        )
        level -= 10.0

    for tick in np.linspace(x_min, x_max, 9):
        x = x_of(float(tick))
        parts.append(
            f'<line x1="{_fmt(x)}" y1="{_fmt(top)}" x2="{_fmt(x)}" y2="{_fmt(bottom)}" '
            f'stroke="{_GRID_COLOR}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{_fmt(x)}" y="{_fmt(bottom + 16)}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="10" fill="{_AXIS_COLOR}">{tick:.0f}</text>'
        )

    parts.append(
        f'<rect x="{_fmt(left)}" y="{_fmt(top)}" width="{_fmt(right - left)}" '
        f'height="{_fmt(bottom - top)}" fill="none" stroke="{_AXIS_COLOR}" stroke-width="1"/>'
    )
    points = " ".join(f"{_fmt(x_of(float(a)))},{_fmt(y_of(float(d)))}" for a, d in zip(angle, db))
    parts.append(
        f'<polyline points="{points}" fill="none" stroke="{_PATTERN_COLOR}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="{_fmt((left + right) / 2.0)}" y="{height - 14}" text-anchor="middle" '
        f'font-family="sans-serif" font-size="11" fill="{_AXIS_COLOR}">{escape(xlabel)}</text>'
    )
    parts.append(
        f'<text x="18" y="{_fmt((top + bottom) / 2.0)}" text-anchor="middle" '
        f'font-family="sans-serif" font-size="11" fill="{_AXIS_COLOR}" '
        f'transform="rotate(-90 18 {_fmt((top + bottom) / 2.0)})">normalised power (dB)</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
