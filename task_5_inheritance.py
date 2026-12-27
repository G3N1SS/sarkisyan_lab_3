"""Задание 5 (средней сложности): наследование «Животное» → «Собака».

Базовый класс Animal хранит общее для всех животных: имя, возраст
и метод introduce. Производный класс Dog наследует это, вызывает
конструктор родителя через super(), переопределяет метод speak
и добавляет своё: породу и команды. Puppy продолжает цепочку
(щенок — это собака), а Cat — второй наследник Animal, он нужен,
чтобы показать полиморфизм: одна и та же функция chorus работает
с любым животным, а голос выбирается по классу объекта.
"""

from typing import Iterable

from lab_utils import plural_ru, print_title, read_int, read_text

YEAR_FORMS = ("год", "года", "лет")


class Animal:
    """Животное — базовый класс."""

    kind = "Животное"

    def __init__(self, name: str, age: int = 0) -> None:
        """Сохранить имя и возраст, проверив их."""
        if not name.strip():
            raise ValueError("имя не может быть пустым")
        if age < 0:
            raise ValueError("возраст не может быть отрицательным")
        self.name = name.strip()
        self.age = age

    def speak(self) -> str:
        """Подать голос (наследники переопределяют этот метод)."""
        return f"{self.name} издаёт звук"

    def introduce(self) -> str:
        """Представиться: метод общий, а голос — свой у каждого класса."""
        years = plural_ru(self.age, YEAR_FORMS)
        return f"{self.kind} {self.name}, {self.age} {years}. {self.speak()}"

    def __repr__(self) -> str:
        """Вернуть запись вида Dog('Шарик', 3)."""
        return f"{type(self).__name__}({self.name!r}, {self.age})"


class Dog(Animal):
    """Собака — животное с породой, которое знает команды."""

    kind = "Собака"

    def __init__(self, name: str, age: int = 0,
                 breed: str = "дворняга") -> None:
        """Вызвать конструктор Animal и добавить породу."""
        super().__init__(name, age)
        self.breed = breed
        self.tricks: list[str] = []

    def speak(self) -> str:
        """Переопределённый метод: собака лает."""
        return f"{self.name} говорит Гав!"

    def introduce(self) -> str:
        """Расширить метод родителя: добавить породу."""
        return f"{super().introduce()} Порода: {self.breed}."

    def learn(self, trick: str) -> None:
        """Выучить команду (повторно не добавляется)."""
        if trick not in self.tricks:
            self.tricks.append(trick)

    def perform(self, trick: str) -> str:
        """Выполнить команду, если она выучена."""
        if trick in self.tricks:
            return f"{self.name} выполняет команду «{trick}»"
        return f"{self.name} не знает команду «{trick}»"


class Puppy(Dog):
    """Щенок — наследник наследника: Puppy → Dog → Animal."""

    kind = "Щенок"

    def speak(self) -> str:
        """Щенок лает по-своему."""
        return f"{self.name} говорит Тяв!"


class Cat(Animal):
    """Кошка — ещё один наследник Animal."""

    kind = "Кошка"

    def speak(self) -> str:
        """Переопределённый метод: кошка мяукает."""
        return f"{self.name} говорит Мяу!"


def chorus(animals: Iterable[Animal]) -> list[str]:
    """Собрать голоса животных, не проверяя их классы (полиморфизм)."""
    return [animal.speak() for animal in animals]


def class_chain(cls: type) -> str:
    """Вернуть порядок поиска методов (MRO) в виде цепочки имён."""
    return " → ".join(parent.__name__ for parent in cls.__mro__)


def main() -> None:
    """Создать собаку и показать наследование и полиморфизм."""
    print_title("Задание 5. Наследование: «Животное» → «Собака»")
    name = read_text("Кличка собаки (Enter = Шарик): ", "Шарик")
    age = read_int("Возраст (0-30, Enter = 3): ", 0, 30, default=3)
    dog = Dog(name, age, breed="овчарка")

    print("\n1) Dog использует конструктор и методы Animal:")
    print("  ", dog.introduce())

    print("\n2) Собственные методы, которых нет у Animal:")
    dog.learn("сидеть")
    print("  ", dog.perform("сидеть"))
    print("  ", dog.perform("голос"))
    print("   hasattr(Animal('Рыбка'), 'learn') ->",
          hasattr(Animal("Рыбка"), "learn"))

    print("\n3) Полиморфизм: один вызов speak(), разные голоса:")
    zoo = [Animal("Рыбка"), dog, Puppy("Бим"), Cat("Мурка")]
    for animal, voice in zip(zoo, chorus(zoo)):
        print(f"   {type(animal).__name__:<7} {voice}")

    print("\n4) Проверка родства классов:")
    print("   isinstance(dog, Animal) ->", isinstance(dog, Animal))
    print("   isinstance(dog, Cat)    ->", isinstance(dog, Cat))
    print("   issubclass(Puppy, Dog)  ->", issubclass(Puppy, Dog))
    print("   порядок поиска методов: ", class_chain(Puppy))


if __name__ == "__main__":
    main()
