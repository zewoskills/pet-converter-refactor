from pet_converter.cli import ConverterCli
from pet_converter.service import ConverterService
from pet_converter.storage import HistoryStore


def run_cli(answers):
    service = ConverterService(HistoryStore())
    queue = iter(answers)
    output = []
    ConverterCli(service, input_fn=lambda _: next(queue), print_fn=output.append).run()
    return output, service


def test_start_shows_default_conversion():
    output, _ = run_cli(["9"])
    assert "12.5 kg = 27,5578 lb" in output


def test_switch_to_temperature():
    output, _ = run_cli(["3", "9"])
    assert "12.5 c = 54,5 f" in output


def test_change_amount():
    output, _ = run_cli(["4", "100", "9"])
    assert "100 kg = 220,4623 lb" in output


def test_invalid_amount_prints_hint():
    output, _ = run_cli(["4", "abc", "9"])
    assert "Введите число, чтобы увидеть результат." in output


def test_negative_weight_prints_hint():
    output, _ = run_cli(["4", "-5", "9"])
    assert "Вес и рост не могут быть отрицательными." in output


def test_swap_units():
    _, service = run_cli(["7", "9"])
    assert (service.state.from_unit, service.state.to_unit) == ("lb", "kg")


def test_change_unit_and_reject_unknown_one():
    output, service = run_cli(["5", "oz", "6", "spaceship", "9"])
    assert service.state.from_unit == "oz"
    assert service.state.to_unit == "lb"
    assert "???" in output


def test_temperature_unit_is_rejected_in_weight_mode():
    _, service = run_cli(["5", "c", "9"])
    assert service.state.from_unit == "kg"


def test_unknown_menu_choice():
    output, _ = run_cli(["0", "9"])
    assert "???" in output


def test_history_lists_successful_conversions():
    output, _ = run_cli(["4", "1", "8", "9"])
    assert output.count("1 kg = 2,2046 lb") == 2
