"""Общие функции лабораторной работы №3.

Модуль импортируют все программы лабораторной: печать заголовка,
ввод с повтором запроса при ошибке и согласование слов с числами.
"""

import math
from typing import Callable

__all__ = [
    "SEPARATOR", "plural_ru", "print_title", "read_float", "read_int",
    "read_text",
]

SEPARATOR = "=" * 50


def print_title(title: str) -> None:
    """Напечатать заголовок между двумя строками-разделителями."""
    print(SEPARATOR)
    print(title)
    print(SEPARATOR)


def plural_ru(number: int, forms: tuple[str, str, str]) -> str:
    """Выбрать форму слова для числа: 1 год, 2 года, 5 лет."""
    number = abs(number)
    if number % 10 == 1 and number % 100 != 11:
        return forms[0]
    if 2 <= number % 10 <= 4 and not 12 <= number % 100 <= 14:
        return forms[1]
    return forms[2]


def _read_number(prompt: str, convert: Callable[[str], float],
                 min_value: float | None, max_value: float | None,
                 default: float | None) -> float:
    """Запрашивать число, пока ввод не станет корректным."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            value = convert(raw.replace(",", "."))
        except ValueError:
            print(f"Ошибка: «{raw}» — некорректное число, повторите ввод.")
            continue
        if not math.isfinite(value):
            print(f"Ошибка: «{raw}» — некорректное число, повторите ввод.")
        elif min_value is not None and value < min_value:
            print(f"Ошибка: число должно быть не меньше {min_value}.")
        elif max_value is not None and value > max_value:
            print(f"Ошибка: число должно быть не больше {max_value}.")
        else:
            return value


def read_int(prompt: str, min_value: int | None = None,
             max_value: int | None = None,
             default: int | None = None) -> int:
    """Запросить целое число; пустой ввод возвращает default."""
    return _read_number(prompt, int, min_value, max_value, default)


def read_float(prompt: str, min_value: float | None = None,
               max_value: float | None = None,
               default: float | None = None) -> float:
    """Запросить вещественное число (понимает десятичную запятую)."""
    return _read_number(prompt, float, min_value, max_value, default)


def read_text(prompt: str, default: str) -> str:
    """Запросить строку; пустой ввод возвращает default."""
    return input(prompt).strip() or default
