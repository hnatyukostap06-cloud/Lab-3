from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Product:
    product_id: int
    name: str
    category: str
    price: Decimal
    quantity: int

    @property
    def stock_value(self) -> Decimal:
        return self.price * self.quantity


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    row_number: int
    reason: str
