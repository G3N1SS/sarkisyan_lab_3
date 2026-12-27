"""Задание 6 (повышенной сложности): наследование от встроенного списка.

NumberList — это list, который хранит только числа и умеет считать
статистику. От list он получает всё готовое: len, for, in, sort,
индексы. Добавлены методы mean, median, unique, above, chunks.

Тонкости наследования от встроенного типа:
  * list написан на C, его методы не вызывают друг друга через наш
    класс: extend не обращается к append. Поэтому проверка значений
    добавлена в каждый метод, который изменяет список;
  * срез, +, * и copy у list возвращают обычный list, поэтому они
    переопределены и возвращают NumberList.
"""

import math
from typing import Iterable, Iterator, SupportsIndex

from lab_utils import print_title, read_text

Number = int | float


def check_number(value: object) -> Number:
    """Вернуть число или возбудить TypeError (bool числом не считается)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"NumberList хранит только числа, получено "
                        f"{value!r} ({type(value).__name__})")
    return value


class NumberList(list):
    """Список чисел с дополнительными методами."""

    def __init__(self, values: Iterable[Number] = ()) -> None:
        """Создать список, проверив каждое значение."""
        super().__init__(map(check_number, values))

    # --- методы list, в которые добавлена проверка ---

    def append(self, value: Number) -> None:
        """Добавить число в конец."""
        super().append(check_number(value))

    def insert(self, index: SupportsIndex, value: Number) -> None:
        """Вставить число перед позицией index."""
        super().insert(index, check_number(value))

    def extend(self, values: Iterable[Number]) -> None:
        """Добавить несколько чисел; при ошибке список не меняется."""
        super().extend([check_number(value) for value in values])

    def __iadd__(self, values: Iterable[Number]) -> "NumberList":
        """Оператор +=: то же, что extend."""
        self.extend(values)
        return self

    def __setitem__(self, index, value) -> None:
        """Заменить элемент или срез, проверив новые значения."""
        if isinstance(index, slice):
            value = [check_number(item) for item in value]
        else:
            check_number(value)
        super().__setitem__(index, value)

    # --- методы list, которые должны возвращать NumberList ---

    def __getitem__(self, index):
        """Вернуть элемент, а для среза — новый NumberList."""
        result = super().__getitem__(index)
        return NumberList(result) if isinstance(index, slice) else result

    def __add__(self, other: list) -> "NumberList":
        """Соединить списки оператором +."""
        if not isinstance(other, list):
            return NotImplemented
        return NumberList(super().__add__(other))

    def __mul__(self, count: SupportsIndex) -> "NumberList":
        """Повторить список count раз."""
        return NumberList(super().__mul__(count))

    __rmul__ = __mul__

    def copy(self) -> "NumberList":
        """Вернуть поверхностную копию."""
        return NumberList(self)

    # --- дополнительные методы ---

    def mean(self) -> float:
        """Среднее арифметическое."""
        self._require_items()
        return math.fsum(self) / len(self)

    def median(self) -> float:
        """Медиана: середина упорядоченного ряда."""
        self._require_items()
        ordered = sorted(self)
        middle = len(ordered) // 2
        if len(ordered) % 2:
            return ordered[middle]
        return (ordered[middle - 1] + ordered[middle]) / 2

    def unique(self) -> "NumberList":
        """Числа без повторов в порядке первого появления."""
        return NumberList(dict.fromkeys(self))

    def above(self, threshold: Number) -> "NumberList":
        """Числа больше порога."""
        return NumberList(item for item in self if item > threshold)

    def chunks(self, size: int) -> Iterator["NumberList"]:
        """Выдавать части по size чисел (последняя может быть короче)."""
        if size < 1:
            raise ValueError("размер части должен быть не меньше 1")
        for start in range(0, len(self), size):
            yield self[start:start + size]

    def _require_items(self) -> None:
        """Запретить статистику для пустого списка."""
        if not self:
            raise ValueError("список пуст")

    def __repr__(self) -> str:
        """Вернуть запись вида NumberList([1, 2, 3])."""
        return f"NumberList({super().__repr__()})"


def parse_numbers(text: str) -> NumberList:
    """Разобрать строку с числами, разделёнными пробелами."""
    numbers = NumberList()
    for word in text.split():
        value = float(word.replace(",", "."))
        if not math.isfinite(value):
            raise ValueError(f"недопустимое число: {word}")
        numbers.append(int(value) if value.is_integer() else value)
    return numbers


def read_numbers(prompt: str, default: str) -> NumberList:
    """Запрашивать строку с числами, пока она не станет корректной."""
    while True:
        try:
            return parse_numbers(read_text(prompt, default))
        except ValueError as error:
            print(f"Ошибка: {error}. Повторите ввод.")


def main() -> None:
    """Показать унаследованные и дополнительные методы списка."""
    print_title("Задание 6. Наследование от встроенного списка")
    numbers = read_numbers("Числа через пробел (Enter = 4 8 15 16 23 42 8): ",
                           "4 8 15 16 23 42 8")

    print("\n1) Унаследовано от list:")
    print(f"   {numbers!r}")
    print(f"   isinstance(numbers, list) -> {isinstance(numbers, list)}")
    print(f"   len = {len(numbers)}, max = {max(numbers)}, "
          f"8 in numbers -> {8 in numbers}, sorted = {sorted(numbers)}")

    print("\n2) Дополнительные методы:")
    print(f"   mean()    = {numbers.mean():.2f}")
    print(f"   median()  = {numbers.median()}")
    print(f"   unique()  = {numbers.unique()}")
    print(f"   above(10) = {numbers.above(10)}")
    print(f"   chunks(3) = {list(numbers.chunks(3))}")

    print("\n3) Срез, + и copy() возвращают NumberList, а не list:")
    for label, value in (("numbers[:2]", numbers[:2]),
                         ("numbers[:1] + [1, 2]", numbers[:1] + [1, 2]),
                         ("numbers.copy()", numbers.copy())):
        print(f"   {label:<21} -> {type(value).__name__}")

    print("\n4) Проверка значений в методах, изменяющих список:")
    size = len(numbers)
    actions = (
        ("append('5')", lambda: numbers.append("5")),
        ("extend([1, None])", lambda: numbers.extend([1, None])),
        ("numbers[0] = True", lambda: numbers.__setitem__(0, True)),
    )
    for label, action in actions:
        try:
            action()
        except TypeError as error:
            print(f"   {label:<18} -> TypeError: {error}")
    print(f"   список не изменился: {len(numbers) == size}")


if __name__ == "__main__":
    main()
