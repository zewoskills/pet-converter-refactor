from datetime import datetime

import pytest

from pet_converter.service import (
    NEGATIVE_MESSAGE,
    NOT_A_NUMBER_MESSAGE,
    UNKNOWN_UNIT_MESSAGE,
    ConverterService,
    InvalidInputError,
)
from pet_converter.storage import HistoryStore

NBSP = "\u00a0"


@pytest.fixture
def history_path(tmp_path):
    return tmp_path / "history.txt"


@pytest.fixture
def service(history_path):
    store = HistoryStore(history_path, clock=lambda: datetime(2026, 12, 11, 9, 30))
    return ConverterService(store)


def convert(service, category, from_unit, to_unit, raw):
    service.select_category(category)
    service.set_unit("from", from_unit)
    service.set_unit("to", to_unit)
    service.set_amount(raw)
    return service.convert_current().result


@pytest.mark.parametrize(
    ("category", "from_unit", "to_unit", "raw", "expected"),
    [
        ("weight", "kg", "lb", "12.5", "27,5578"),
        ("weight", "kg", "lb", "1", "2,2046"),
        ("weight", "lb", "oz", "1", "16"),
        ("weight", "g", "kg", "1500", "1,5"),
        ("length", "m", "cm", "1.5", "150"),
        ("length", "ft", "in", "1", "12"),
        ("length", "in", "cm", "10", "25,4"),
        ("temperature", "c", "f", "100", "212"),
        ("temperature", "f", "c", "0", "-17,7778"),
        ("temperature", "c", "f", "-40", "-40"),
    ],
)
def test_conversions(service, category, from_unit, to_unit, raw, expected):
    assert convert(service, category, from_unit, to_unit, raw) == expected


def test_result_is_rounded_to_four_decimals(service):
    assert convert(service, "weight", "oz", "kg", "1") == "0,0283"


def test_thousands_are_separated_with_non_breaking_space(service):
    assert convert(service, "weight", "kg", "g", "1000") == f"1{NBSP}000{NBSP}000"


def test_comma_is_accepted_as_decimal_separator(service):
    assert convert(service, "weight", "kg", "g", "12,5") == f"12{NBSP}500"


@pytest.mark.parametrize("raw", ["abc", "", "nan", "inf", "-inf"])
def test_not_a_number_is_rejected(service, raw):
    with pytest.raises(InvalidInputError, match=NOT_A_NUMBER_MESSAGE):
        convert(service, "weight", "kg", "lb", raw)


@pytest.mark.parametrize("category", ["weight", "length"])
def test_negative_weight_and_length_are_rejected(service, category):
    service.select_category(category)
    service.set_amount("-1")
    with pytest.raises(InvalidInputError, match=NEGATIVE_MESSAGE):
        service.convert_current()


def test_negative_temperature_is_allowed(service):
    assert convert(service, "temperature", "c", "f", "-10") == "14"


def test_select_category_sets_default_units(service):
    service.select_category("length")
    assert (service.state.from_unit, service.state.to_unit) == ("cm", "in")
    service.select_category("temperature")
    assert (service.state.from_unit, service.state.to_unit) == ("c", "f")


@pytest.mark.parametrize("unit", ["spaceship", "", "c"])
def test_unknown_unit_is_rejected_in_weight_mode(service, unit):
    with pytest.raises(InvalidInputError, match=UNKNOWN_UNIT_MESSAGE.replace("?", r"\?")):
        service.set_unit("from", unit)
    assert service.state.from_unit == "kg"


def test_swap_units(service):
    service.swap_units()
    assert (service.state.from_unit, service.state.to_unit) == ("lb", "kg")


def test_successful_conversion_is_written_to_history_file(service, history_path):
    service.set_amount("1")
    service.convert_current()
    assert history_path.read_text(encoding="utf-8") == "2026-12-11 09:30 | 1 kg = 2,2046 lb\n"
    assert service.history_lines() == ("1 kg = 2,2046 lb",)


def test_failed_conversion_is_not_written_to_history(service, history_path):
    service.set_amount("abc")
    with pytest.raises(InvalidInputError):
        service.convert_current()
    assert service.history_lines() == ()
    assert not history_path.exists()
