"""Reproducible dataset generation and eager/lazy measurements."""
import csv
import random
import time
import tracemalloc
from pathlib import Path

from stream_processor.models import Product
from stream_processor.pipeline import build_pipeline

CATEGORIES = ("Electronics", "Home", "Books", "Clothing", "Sports")


def generate_dataset(path: Path, count: int, seed: int = 2026, invalid_every: int = 997) -> None:
    """Create deterministic shop CSV. Every invalid_every-th row has a bad price."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed + count)
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(("product_id", "name", "category", "price", "quantity"))
        for index in range(1, count + 1):
            price = "invalid" if invalid_every and index % invalid_every == 0 else f"{rng.uniform(1, 2500):.2f}"
            writer.writerow((index, f"Product {index}", CATEGORIES[(index - 1) % len(CATEGORIES)], price, rng.randint(0, 250)))


def read_all_eager(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def consume_lazy(path: Path) -> int:
    return sum(1 for _ in build_pipeline(path))


def _measure(function, path: Path):
    tracemalloc.start()
    started = time.perf_counter()
    result = function(path)
    elapsed = time.perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed, peak


def _first_eager(path: Path) -> Product | None:
    # Eagerly validate/materialize the complete dataset and filtered result first.
    filtered = [product for product in list(build_pipeline(path)) if product.price >= 100]
    return filtered[0] if filtered else None


def _first_lazy(path: Path) -> Product | None:
    return next((product for product in build_pipeline(path) if product.price >= 100), None)


def measure_first_result(path: Path) -> tuple[float, float]:
    """Return eager and lazy time-to-first-result (including required setup)."""
    values = []
    for function in (_first_eager, _first_lazy):
        started = time.perf_counter()
        function(path)
        values.append(time.perf_counter() - started)
    return values[0], values[1]


def benchmark(path: Path) -> dict[str, float | int]:
    # Both variants parse, validate, normalize, and consume every valid record.
    # Eager retains every Product; lazy keeps only the current record.
    eager, eager_time, eager_peak = _measure(lambda p: len(list(build_pipeline(p))), path)
    lazy, lazy_time, lazy_peak = _measure(consume_lazy, path)
    eager_first, lazy_first = measure_first_result(path)
    # Count physical data records separately; this small pass is outside tracemalloc.
    with path.open("r", encoding="utf-8", newline="") as source:
        records = max(sum(1 for _ in source) - 1, 0)
    return {
        "records": records,
        "invalid_records": records - eager,
        "valid_records": lazy,
        "eager_seconds": eager_time,
        "lazy_seconds": lazy_time,
        "eager_peak_mib": eager_peak / (1024 * 1024),
        "lazy_peak_mib": lazy_peak / (1024 * 1024),
        "eager_first_seconds": eager_first,
        "lazy_first_seconds": lazy_first,
    }
