"""Small examples of the iterable/iterator protocol."""


class NumberIterator:
    """One-shot iterator yielding integers in [start, stop)."""

    def __init__(self, start: int, stop: int) -> None:
        self.current = start
        self.stop = stop

    def __iter__(self) -> "NumberIterator":
        return self

    def __next__(self) -> int:
        if self.current >= self.stop:
            raise StopIteration
        value = self.current
        self.current += 1
        return value


class NumberRange:
    """Reusable iterable; each iter() call gets an independent iterator."""

    def __init__(self, start: int, stop: int) -> None:
        self.start = start
        self.stop = stop

    def __iter__(self) -> NumberIterator:
        return NumberIterator(self.start, self.stop)
