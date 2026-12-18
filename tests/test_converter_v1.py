import pytest

import converter

NBSP = "\u00a0"
NOT_A_NUMBER = "Введите число, чтобы увидеть результат."
NEGATIVE = "Вес и рост не могут быть отрицательными."


@pytest.fixture(autouse=True)
def clean_state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    converter.ACTIVE = "weight"
    converter.FROM_UNIT = "kg"
    converter.TO_UNIT = "lb"
    converter.HISTORY.clear()


def run_conversion(category, from_unit, to_unit, raw):
    converter.ACTIVE = category
    converter.FROM_UNIT = from_unit
    converter.TO_UNIT = to_unit
    return converter.show(raw)


def run_main(monkeypatch, answers):
    queue = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _="": next(queue))
    converter.main()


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
def test_conversions(category, from_unit, to_unit, raw, expected):
    assert run_conversion(category, from_unit, to_unit, raw) == expected


def test_result_is_rounded_to_four_decimals():
    assert run_conversion("weight", "oz", "kg", "1") == "0,0283"


def test_thousands_are_separated_with_non_breaking_space():
    assert run_conversion("weight", "kg", "g", "1000") == f"1{NBSP}000{NBSP}000"


def test_comma_is_accepted_as_decimal_separator():
    assert run_conversion("weight", "kg", "g", "12,5") == f"12{NBSP}500"


@pytest.mark.parametrize("raw", ["abc", "", "nan", "inf", "-inf"])
def test_not_a_number_shows_hint(raw, capsys):
    assert run_conversion("weight", "kg", "lb", raw) == "—"
    assert NOT_A_NUMBER in capsys.readouterr().out


@pytest.mark.parametrize(("category", "from_unit", "to_unit"), [("weight", "kg", "lb"), ("length", "cm", "in")])
def test_negative_weight_and_length_are_rejected(category, from_unit, to_unit, capsys):
    assert run_conversion(category, from_unit, to_unit, "-1") == "—"
    assert NEGATIVE in capsys.readouterr().out


def test_negative_temperature_is_allowed(capsys):
    assert run_conversion("temperature", "c", "f", "-10") == "14"
    assert NEGATIVE not in capsys.readouterr().out


def test_successful_conversion_is_written_to_history_file(tmp_path):
    run_conversion("weight", "kg", "lb", "1")
    content = (tmp_path / "history.txt").read_text(encoding="utf-8")
    assert "1 kg = 2,2046 lb" in content
    assert converter.HISTORY == ["1 kg = 2,2046 lb"]


def test_failed_conversion_is_not_written_to_history():
    run_conversion("weight", "kg", "lb", "abc")
    assert converter.HISTORY == []


def test_main_switches_to_temperature(monkeypatch, capsys):
    run_main(monkeypatch, ["3", "9"])
    assert "12.5 c = 54,5 f" in capsys.readouterr().out


def test_main_swaps_units(monkeypatch):
    run_main(monkeypatch, ["7", "9"])
    assert (converter.FROM_UNIT, converter.TO_UNIT) == ("lb", "kg")


def test_main_changes_unit_and_rejects_unknown_one(monkeypatch, capsys):
    run_main(monkeypatch, ["5", "oz", "6", "spaceship", "9"])
    output = capsys.readouterr().out
    assert converter.FROM_UNIT == "oz"
    assert converter.TO_UNIT == "lb"
    assert "???" in output


def test_main_rejects_temperature_unit_in_weight_mode(monkeypatch):
    run_main(monkeypatch, ["5", "c", "9"])
    assert converter.FROM_UNIT == "kg"


def test_main_unknown_choice_prints_question_marks(monkeypatch, capsys):
    run_main(monkeypatch, ["0", "9"])
    assert "???" in capsys.readouterr().out
