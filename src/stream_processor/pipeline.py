from collections.abc import Iterator
from pathlib import Path

from stream_processor.filters import normalize_products
from stream_processor.models import Product, ValidationIssue
from stream_processor.parsers import products_from_lines
from stream_processor.readers import read_lines


def build_pipeline(path: Path, issues: list[ValidationIssue] | None = None) -> Iterator[Product]:
    """CSV source -> line reader -> parser -> validation -> transformation."""
    yield from normalize_products(products_from_lines(read_lines(path), issues))
