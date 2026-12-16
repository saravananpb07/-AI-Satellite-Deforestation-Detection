"""Deforestation ratio and change detection calculation service."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ChangeDetectionResult:
    previous_area: float       # hectares
    current_area: float        # hectares
    affected_area: float       # hectares lost
    deforestation_ratio: float # percentage (0-100)
    change_detected: bool


def calculate_deforestation_ratio(
    previous_forest_area: float,
    current_forest_area: float,
) -> ChangeDetectionResult:
    """
    Calculate the deforestation ratio between two measurements.

    This service is designed to later accept actual geospatial pixel/mask data.
    Currently accepts pre-computed area values in hectares.

    Args:
        previous_forest_area: Total forested area before the event (ha)
        current_forest_area:  Total forested area after the event (ha)

    Returns:
        ChangeDetectionResult with all derived metrics.
    """
    if previous_forest_area <= 0:
        raise ValueError("previous_forest_area must be greater than 0")

    affected_area = max(0.0, previous_forest_area - current_forest_area)
    deforestation_ratio = (affected_area / previous_forest_area) * 100.0
    change_detected = deforestation_ratio > 0.0

    return ChangeDetectionResult(
        previous_area=round(previous_forest_area, 2),
        current_area=round(current_forest_area, 2),
        affected_area=round(affected_area, 2),
        deforestation_ratio=round(deforestation_ratio, 2),
        change_detected=change_detected,
    )


def is_significant_deforestation(ratio: float, threshold: float = 5.0) -> bool:
    """
    Determine whether deforestation exceeds the alert threshold.

    Args:
        ratio:     Deforestation ratio in percent.
        threshold: Minimum percentage to trigger an alert (default 5%).
    """
    return ratio >= threshold
