from collections.abc import Callable
from functools import partial

from pet_converter.service import ConverterService, InvalidInputError, Side

TITLE = "ЛАПКИ — конвертер единиц для питомцев"
MENU = (
    "1) вес  2) рост  3) температура  4) значение  5) из  6) в  7) поменять  "
    "8) история  9) выход"
)
UNIT_HINT = "(kg g lb oz cm m in ft c f)"
CATEGORY_CHOICES = {"1": "weight", "2": "length", "3": "temperature"}
EXIT_CHOICE = "9"
UNKNOWN_CHOICE = "???"


class ConverterCli:
    def __init__(
        self,
        service: ConverterService,
        input_fn: Callable[[str], str] = input,
        print_fn: Callable[[str], None] = print,
    ) -> None:
        self._service = service
        self._input = input_fn
        self._print = print_fn
        self._commands: dict[str, Callable[[], None]] = {
            "4": self._change_amount,
            "5": partial(self._change_unit, "from", "из единицы"),
            "6": partial(self._change_unit, "to", "в единицу"),
            "7": self._swap,
            "8": self._show_history,
        }
        for choice, name in CATEGORY_CHOICES.items():
            self._commands[choice] = partial(self._select_category, name)

    def run(self) -> None:
        self._print(TITLE)
        self._show()
        while True:
            self._print(MENU)
            choice = self._input("> ")
            if choice == EXIT_CHOICE:
                return
            command = self._commands.get(choice)
            if command is None:
                self._print(UNKNOWN_CHOICE)
                continue
            command()

    def _show(self) -> None:
        try:
            conversion = self._service.convert_current()
        except InvalidInputError as error:
            self._print(str(error))
            return
        self._print(conversion.line)

    def _select_category(self, name: str) -> None:
        self._service.select_category(name)
        self._show()

    def _change_amount(self) -> None:
        self._service.set_amount(self._input("значение: "))
        self._show()

    def _change_unit(self, side: Side, label: str) -> None:
        unit = self._input(f"{label} {UNIT_HINT}: ")
        try:
            self._service.set_unit(side, unit)
        except InvalidInputError as error:
            self._print(str(error))
            return
        self._show()

    def _swap(self) -> None:
        self._service.swap_units()
        self._show()

    def _show_history(self) -> None:
        for line in self._service.history_lines():
            self._print(line)
