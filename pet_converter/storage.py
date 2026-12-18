from collections.abc import Callable
from datetime import datetime
from pathlib import Path

TIME_FORMAT = "%Y-%m-%d %H:%M"


class HistoryStore:
    def __init__(
        self,
        path: Path | None = None,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._path = path
        self._clock = clock
        self._lines: list[str] = []

    def add(self, line: str) -> None:
        self._lines.append(line)
        if self._path is None:
            return
        stamp = self._clock().strftime(TIME_FORMAT)
        with self._path.open("a", encoding="utf-8") as file:
            file.write(f"{stamp} | {line}\n")

    def lines(self) -> tuple[str, ...]:
        return tuple(self._lines)
