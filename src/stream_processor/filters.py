from collections.abc import Iterable, Iterator

from stream_processor.models import Product


def filter_by_category(products: Iterable[Product], category: str) -> Iterator[Product]:
    wanted = category.strip().casefold()
    for product in products:
        if product.category.casefold() == wanted:
            yield product


def search_products(
    products: Iterable[Product], *, product_id: int | None = None, name: str | None = None
) -> Iterator[Product]:
    """Lazy exact-ID and case-insensitive substring search."""
    needle = name.casefold() if name else None
    for product in products:
        if product_id is not None and product.product_id == product_id:
            yield product
        elif needle is not None and needle in product.name.casefold():
            yield product


def low_stock(products: Iterable[Product], threshold: int = 5) -> Iterator[Product]:
    if threshold < 0:
        raise ValueError("threshold must be non-negative")
    for product in products:
        if product.quantity <= threshold:
            yield product


def normalize_products(products: Iterable[Product]) -> Iterator[Product]:
    """Transformation stage: normalize display strings, preserving numeric fields."""
    for product in products:
        yield Product(product.product_id, " ".join(product.name.split()), product.category.strip().title(), product.price, product.quantity)
