from dataclasses import dataclass
from typing import Protocol

GRAMS_PER_KILOGRAM = 1000
GRAMS_PER_POUND = 453.59237
GRAMS_PER_OUNCE = 28.349523125
CM_PER_METER = 100
CM_PER_INCH = 2.54
CM_PER_FOOT = 30.48

FAHRENHEIT_OFFSET = 32
FAHRENHEIT_STEP = 9
CELSIUS_STEP = 5


class ConversionStrategy(Protocol):
    allows_negative: bool
    units: tuple[str, ...]

    def convert(self, value: float, from_unit: str, to_unit: str) -> float: ...


class FactorConversion:
    """Strategy for units that share a base unit (grams, centimeters)."""

    allows_negative = False

    def __init__(self, factors: dict[str, float]) -> None:
        self._factors = factors
        self.units = tuple(factors)

    def convert(self, value: float, from_unit: str, to_unit: str) -> float:
        return value * self._factors[from_unit] / self._factors[to_unit]


class TemperatureConversion:
    """Strategy for Celsius and Fahrenheit."""

    allows_negative = True
    units = ("c", "f")

    def convert(self, value: float, from_unit: str, to_unit: str) -> float:
        if from_unit == "f":
            celsius = (value - FAHRENHEIT_OFFSET) * CELSIUS_STEP / FAHRENHEIT_STEP
        else:
            celsius = value
        if to_unit == "f":
            return celsius * FAHRENHEIT_STEP / CELSIUS_STEP + FAHRENHEIT_OFFSET
        return celsius


@dataclass(frozen=True)
class Category:
    conversion: ConversionStrategy
    default_from: str
    default_to: str


CATEGORIES: dict[str, Category] = {
    "weight": Category(
        FactorConversion(
            {
                "kg": GRAMS_PER_KILOGRAM,
                "g": 1,
                "lb": GRAMS_PER_POUND,
                "oz": GRAMS_PER_OUNCE,
            }
        ),
        "kg",
        "lb",
    ),
    "length": Category(
        FactorConversion(
            {"cm": 1, "m": CM_PER_METER, "in": CM_PER_INCH, "ft": CM_PER_FOOT}
        ),
        "cm",
        "in",
    ),
    "temperature": Category(TemperatureConversion(), "c", "f"),
}
