import math
from dataclasses import dataclass
from typing import Literal

from pet_converter.storage import HistoryStore
from pet_converter.units import CATEGORIES, Category

NOT_A_NUMBER_MESSAGE = "Введите число, чтобы увидеть результат."
NEGATIVE_MESSAGE = "Вес и рост не могут быть отрицательными."
UNKNOWN_UNIT_MESSAGE = "???"

RESULT_DECIMALS = 4
THOUSANDS_SEPARATOR = "\u00a0"
DECIMAL_SEPARATOR = ","

Side = Literal["from", "to"]


class InvalidInputError(ValueError):
    """Raised when user input cannot be accepted."""


@dataclass
class ConverterState:
    category: str = "weight"
    from_unit: str = "kg"
    to_unit: str = "lb"
    amount: str = "12.5"


@dataclass(frozen=True)
class ConversionResult:
    result: str
    line: str


def parse_amount(raw: str) -> float:
    try:
        value = float(raw.replace(",", "."))
    except ValueError:
        raise InvalidInputError(NOT_A_NUMBER_MESSAGE) from None
    if not math.isfinite(value):
        raise InvalidInputError(NOT_A_NUMBER_MESSAGE)
    return value


def format_number(value: float) -> str:
    text = f"{round(value, RESULT_DECIMALS):,.{RESULT_DECIMALS}f}".rstrip("0").removesuffix(".")
    return text.replace(",", THOUSANDS_SEPARATOR).replace(".", DECIMAL_SEPARATOR)


class ConverterService:
    def __init__(self, history: HistoryStore) -> None:
        self._history = history
        self.state = ConverterState()

    @property
    def category(self) -> Category:
        return CATEGORIES[self.state.category]

    def select_category(self, name: str) -> None:
        category = CATEGORIES[name]
        self.state.category = name
        self.state.from_unit = category.default_from
        self.state.to_unit = category.default_to

    def set_amount(self, raw: str) -> None:
        self.state.amount = raw

    def set_unit(self, side: Side, unit: str) -> None:
        if unit not in self.category.conversion.units:
            raise InvalidInputError(UNKNOWN_UNIT_MESSAGE)
        if side == "from":
            self.state.from_unit = unit
        else:
            self.state.to_unit = unit

    def swap_units(self) -> None:
        self.state.from_unit, self.state.to_unit = self.state.to_unit, self.state.from_unit

    def history_lines(self) -> tuple[str, ...]:
        return self._history.lines()

    def convert_current(self) -> ConversionResult:
        state = self.state
        value = parse_amount(state.amount)
        conversion = self.category.conversion
        if value < 0 and not conversion.allows_negative:
            raise InvalidInputError(NEGATIVE_MESSAGE)
        result = format_number(conversion.convert(value, state.from_unit, state.to_unit))
        line = f"{state.amount} {state.from_unit} = {result} {state.to_unit}"
        self._history.add(line)
        return ConversionResult(result, line)
