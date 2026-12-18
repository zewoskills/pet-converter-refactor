from pathlib import Path

from pet_converter.cli import ConverterCli
from pet_converter.service import ConverterService
from pet_converter.storage import HistoryStore

HISTORY_PATH = Path("history.txt")


def main() -> None:
    service = ConverterService(HistoryStore(HISTORY_PATH))
    ConverterCli(service).run()


if __name__ == "__main__":
    main()
