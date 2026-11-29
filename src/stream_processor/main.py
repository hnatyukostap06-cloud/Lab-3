import argparse
from decimal import Decimal
from itertools import chain, count, islice
from pathlib import Path

from stream_processor.analytics import batches, category_statistics, most_expensive
from stream_processor.experiments import benchmark, generate_dataset
from stream_processor.filters import filter_by_category, low_stock, search_products
from stream_processor.models import ValidationIssue
from stream_processor.pipeline import build_pipeline

CATEGORY_LABELS = {
    "Electronics": "Електроніка",
    "Home": "Товари для дому",
    "Books": "Книги",
    "Clothing": "Одяг",
    "Sports": "Спорт",
}


def display_name(name: str) -> str:
    """Translate the generated sample name for terminal display only."""
    if name.startswith("Product "):
        return f"Товар №{name.removeprefix('Product ')}"
    return name


def display_product(product) -> str:
    category = CATEGORY_LABELS.get(product.category, product.category)
    return (
        f"ID: {product.product_id}; назва: {display_name(product.name)}; "
        f"категорія: {category}; ціна: {product.price:.2f}; "
        f"кількість: {product.quantity}"
    )


def display_benchmark(results: dict[str, float | int]) -> None:
    print(f"Кількість записів: {results['records']:,}".replace(",", " "))
    print(f"Валідних записів: {results['valid_records']:,}".replace(",", " "))
    print(f"Пропущено некоректних записів: {results['invalid_records']:,}".replace(",", " "))
    print(f"Eager — час повного проходу: {results['eager_seconds']:.3f} с")
    print(f"Lazy — час повного проходу: {results['lazy_seconds']:.3f} с")
    print(f"Eager — пікова пам'ять: {results['eager_peak_mib']:.3f} MiB")
    print(f"Lazy — пікова пам'ять: {results['lazy_peak_mib']:.3f} MiB")
    print(f"Eager — час до першого результату: {results['eager_first_seconds']:.6f} с")
    print(f"Lazy — час до першого результату: {results['lazy_first_seconds']:.6f} с")


def demo(path: Path) -> None:
    issues: list[ValidationIssue] = []
    products = build_pipeline(path, issues)
    # The generator expression remains lazy until inventory_value consumes it.
    values = (product.stock_value for product in products)
    total = sum(values, Decimal("0"))
    print(f"Валідних записів про товари: {sum(1 for _ in build_pipeline(path))}")
    print(f"Пропущено некоректних записів: {len(issues)}")
    print(f"Загальна вартість товарних залишків: {total:.2f}")

    best = most_expensive(build_pipeline(path))
    print(f"Найдорожчий товар: {display_product(best)}" if best else "Немає валідних товарів")
    print("Перші 5 товарів у категорії «Електроніка»:")
    for product in islice(filter_by_category(build_pipeline(path), "Electronics"), 5):
        print(f"  {display_product(product)}")
    print("Товари з низьким запасом (перші 5):")
    for product in islice(low_stock(build_pipeline(path), 5), 5):
        print(f"  {display_product(product)}")
    sizes = [len(batch) for batch in islice(batches(build_pipeline(path), 1000), 3)]
    print(f"Розмір перших batch-пакетів: {sizes}")
    print("Статистика за категоріями:")
    for category, stats in category_statistics(build_pipeline(path)).items():
        label = CATEGORY_LABELS.get(category, category)
        print(
            f"  {label}: товарів — {stats['count']}, одиниць на складі — "
            f"{stats['units']}, вартість залишків — {stats['stock_value']:.2f}"
        )
    found = next(search_products(build_pipeline(path), product_id=1), None)
    print("Результат пошуку за ID:", display_product(found) if found else "не знайдено")
    # The infinite count() iterator is always bounded by islice here.
    print("Обмежений потік count:", list(islice(count(10, 5), 4)))
    print("Приклад chain:", list(islice(chain((1, 2), (3, 4)), 3)))


def main() -> None:
    parser = argparse.ArgumentParser(description="Потокова обробка CSV-каталогу інтернет-магазину")
    parser.add_argument("command", choices=("demo", "generate", "benchmark"), nargs="?", default="demo")
    parser.add_argument("path", nargs="?", type=Path, default=Path("data/input.csv"))
    parser.add_argument("--count", type=int, default=100_000)
    args = parser.parse_args()
    if args.command == "generate":
        generate_dataset(args.path, args.count)
        print(f"Створено файл {args.path}: {args.count:,} записів".replace(",", " "))
    elif args.command == "benchmark":
        display_benchmark(benchmark(args.path))
    else:
        demo(args.path)


if __name__ == "__main__":
    main()
