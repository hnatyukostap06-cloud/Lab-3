import csv
from collections.abc import Iterable, Iterator
from pathlib import Path


def read_lines(path: Path) -> Iterator[str]:
    """Yield physical input lines without loading the file into memory."""
    with path.open("r", encoding="utf-8", newline="") as source:
        yield from source


def parse_csv_rows(lines: Iterable[str]) -> Iterator[tuple[int, dict[str, str]]]:
    """Parse a CSV line stream, yielding row number and string-valued fields."""
    reader = csv.DictReader(lines)
    for row_number, row in enumerate(reader, start=2):
        yield row_number, {key: (value or "") for key, value in row.items() if key}
