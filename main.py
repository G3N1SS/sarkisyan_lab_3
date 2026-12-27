"""Лабораторная работа №3. Объектно-ориентированное программирование.

Меню для запуска заданий варианта 5: 5, 7, 1 (средней сложности)
и 6, 8 (повышенной сложности).
"""

import task_1_book
import task_5_inheritance
import task_6_list_inheritance
import task_7_operator_plus
import task_8_property
from lab_utils import print_title

MENU = {
    "1": ("Наследование «Животное» → «Собака» (средн. 5)",
          task_5_inheritance.main),
    "2": ("Перегрузка оператора + (средн. 7)", task_7_operator_plus.main),
    "3": ("Класс «Книга» (средн. 1)", task_1_book.main),
    "4": ("Наследование от встроенного списка (повыш. 6)",
          task_6_list_inheritance.main),
    "5": ("Класс с использованием property (повыш. 8)",
          task_8_property.main),
}


def main() -> None:
    """Показывать меню и запускать выбранное задание до выхода."""
    while True:
        print_title("Лабораторная работа №3, вариант 5")
        for key, (title, _) in MENU.items():
            print(f"{key}. {title}")
        print("0. Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            print("Выход из программы.")
            break
        elif choice in MENU:
            MENU[choice][1]()
        else:
            print("Нет такого пункта меню, попробуйте ещё раз.")


if __name__ == "__main__":
    main()
