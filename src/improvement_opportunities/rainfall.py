"""Small example of an auditable engineering unit conversion."""

import math


def rainfall_volume_m3(depth_mm: float, area_km2: float) -> float:
    """Return uniform gross rainfall volume in cubic metres.

    Volume = depth (mm) * 0.001 m/mm * area (km²) * 1,000,000 m²/km².
    Depth must be finite and nonnegative; area must be finite and positive.
    Assumes uniform rainfall over the supplied horizontal area. No losses,
    runoff coefficient, infiltration, storage or routing are applied.

    Raises:
        ValueError: An input is invalid or the result is not finite.
    """
    if not math.isfinite(depth_mm) or depth_mm < 0:
        raise ValueError("Rainfall depth must be finite and nonnegative (mm).")
    if not math.isfinite(area_km2) or area_km2 <= 0:
        raise ValueError("Catchment area must be finite and positive (km²).")

    volume_m3 = depth_mm * area_km2 * 1_000.0
    if not math.isfinite(volume_m3):
        raise ValueError("Calculated rainfall volume is not finite (m³).")
    return volume_m3
