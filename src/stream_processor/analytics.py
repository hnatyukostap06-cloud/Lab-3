from collections.abc import Iterable, Iterator
from decimal import Decimal
from itertools import islice

from stream_processor.models import Product


def category_statistics(products: Iterable[Product]) -> dict[str, dict[str, Decimal | int]]:
    """One-pass aggregation; memory is proportional to number of categories."""
    stats: dict[str, dict[str, Decimal | int]] = {}
    for product in products:
        item = stats.setdefault(product.category, {"count": 0, "units": 0, "stock_value": Decimal("0")})
        item["count"] = int(item["count"]) + 1
        item["units"] = int(item["units"]) + product.quantity
        item["stock_value"] = Decimal(item["stock_value"]) + product.stock_value
    return stats


def inventory_value(products: Iterable[Product]) -> Decimal:
    return sum((product.stock_value for product in products), Decimal("0"))


def most_expensive(products: Iterable[Product]) -> Product | None:
    best = None
    for product in products:
        if best is None or product.price > best.price:
            best = product
    return best


def streaming_average(values: Iterable[Decimal]) -> Decimal:
    total, count = Decimal("0"), 0
    for value in values:
        total += value
        count += 1
    return total / count if count else Decimal("0")


def batches(iterable: Iterable[Product], size: int) -> Iterator[list[Product]]:
    """Yield lists of at most size items using itertools.islice."""
    if size <= 0:
        raise ValueError("batch size must be positive")
    iterator = iter(iterable)
    while batch := list(islice(iterator, size)):
        yield batch
