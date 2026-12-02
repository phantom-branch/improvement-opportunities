"""Independent checks of the documented SI unit conversion."""

import math

import pytest

from improvement_opportunities.rainfall import rainfall_volume_m3


@pytest.mark.parametrize(
    ("depth_mm", "area_km2", "expected_m3"),
    [
        # 1 mm over 1 km²: 0.001 m × 1,000,000 m² = 1,000 m³.
        (1.0, 1.0, 1_000.0),
        # 25 mm over 2 km²: 0.025 m × 2,000,000 m² = 50,000 m³.
        (25.0, 2.0, 50_000.0),
        # 12.3 mm over 4.56 km²: 0.0123 m × 4,560,000 m² = 56,088 m³.
        (12.3, 4.56, 56_088.0),
        (0.0, 2.0, 0.0),
    ],
)
def test_rainfall_volume_reference(depth_mm: float, area_km2: float, expected_m3: float) -> None:
    # This exact unit conversion has only ordinary floating-point rounding error.
    assert rainfall_volume_m3(depth_mm, area_km2) == pytest.approx(expected_m3, rel=1e-12, abs=1e-9)


@pytest.mark.parametrize(
    ("depth_mm", "area_km2"),
    [
        (-1.0, 1.0),
        (1.0, 0.0),
        (1.0, -1.0),
        (math.nan, 1.0),
        (1.0, math.inf),
    ],
)
def test_rainfall_volume_rejects_invalid_inputs(depth_mm: float, area_km2: float) -> None:
    with pytest.raises(ValueError):
        rainfall_volume_m3(depth_mm, area_km2)
