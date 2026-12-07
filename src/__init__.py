"""Smart Cooling System berbasis Logika Fuzzy Mamdani."""

from .fuzzy_cooling import (
    RULE_DEFINITIONS,
    SmartCoolingFuzzySystem,
    classify_fan_speed,
)

__all__ = [
    "RULE_DEFINITIONS",
    "SmartCoolingFuzzySystem",
    "classify_fan_speed",
]
