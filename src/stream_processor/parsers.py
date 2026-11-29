from collections.abc import Iterable, Iterator
from decimal import Decimal, InvalidOperation

from stream_processor.models import Product, ValidationIssue


EXPECTED_FIELDS = ("product_id", "name", "category", "price", "quantity")


def clean_rows(
    rows: Iterable[tuple[int, dict[str, str]]],
) -> Iterator[tuple[int, dict[str, str]]]:
    """Trim whitespace in each parsed field while preserving the row number."""
    for row_number, row in rows:
        yield row_number, {key.strip(): value.strip() for key, value in row.items()}


def validate_products(
    rows: Iterable[tuple[int, dict[str, str]]],
    issues: list[ValidationIssue] | None = None,
) -> Iterator[Product]:
    """Validate field presence/types/domain constraints and yield valid products."""
    for row_number, row in rows:
        try:
            missing = [field for field in EXPECTED_FIELDS if not row.get(field, "").strip()]
            if missing:
                raise ValueError(f"не заповнено обов'язкові поля: {', '.join(missing)}")
            product_id = int(row["product_id"])
            if product_id <= 0:
                raise ValueError("product_id має бути додатним цілим числом")
            name, category = row["name"].strip(), row["category"].strip()
            if not name or not category:
                raise ValueError("name і category не мають бути порожніми")
            try:
                price = Decimal(row["price"])
            except InvalidOperation as error:
                raise ValueError("price має бути десятковим числом") from error
            if not price.is_finite() or price < 0:
                raise ValueError("price має бути скінченним невід'ємним числом")
            quantity = int(row["quantity"])
            if quantity < 0:
                raise ValueError("quantity має бути невід'ємним цілим числом")
            yield Product(product_id, name, category, price, quantity)
        except (ValueError, TypeError) as error:
            if issues is not None:
                issues.append(ValidationIssue(row_number, str(error)))


def products_from_lines(lines: Iterable[str], issues: list[ValidationIssue] | None = None) -> Iterator[Product]:
    """Convenient composition: CSV parsing followed by validation."""
    from stream_processor.readers import parse_csv_rows

    yield from validate_products(clean_rows(parse_csv_rows(lines)), issues)
