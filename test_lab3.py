"""Тесты программ лабораторной работы №3 (запуск: pytest -v)."""

import pytest

import lab_utils
import main
import task_1_book
import task_5_inheritance
import task_6_list_inheritance
import task_7_operator_plus
import task_8_property
from task_1_book import Book
from task_5_inheritance import Animal, Cat, Dog, Puppy, chorus, class_chain
from task_6_list_inheritance import NumberList, parse_numbers
from task_7_operator_plus import Money, Wallet
from task_8_property import ABSOLUTE_ZERO, Temperature


def feed_input(monkeypatch, *answers):
    """Подменить input: он будет по очереди возвращать answers."""
    iterator = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(iterator))


# ---------- lab_utils ----------

def test_read_int_repeats_until_valid(monkeypatch, capsys):
    """read_int повторяет запрос при ошибке и выходе из диапазона."""
    feed_input(monkeypatch, "abc", "-1", "31", "7")
    assert lab_utils.read_int("N: ", 0, 30) == 7
    output = capsys.readouterr().out
    assert "некорректное число" in output
    assert "не меньше 0" in output
    assert "не больше 30" in output


def test_read_float_and_text_defaults(monkeypatch):
    """Десятичная запятая и значения по умолчанию при пустом вводе."""
    feed_input(monkeypatch, "nan", "inf", "36,6", "", "  ")
    assert lab_utils.read_float("t: ") == 36.6
    assert lab_utils.read_float("t: ", default=25.0) == 25.0
    assert lab_utils.read_text("s: ", "Шарик") == "Шарик"


@pytest.mark.parametrize("number, expected", [
    (1, "год"), (3, "года"), (5, "лет"), (11, "лет"), (12, "лет"),
    (21, "год"), (0, "лет"),
])
def test_plural_ru(number, expected):
    """Форма слова согласуется с числом."""
    assert lab_utils.plural_ru(number, ("год", "года", "лет")) == expected


# ---------- задание 5: наследование ----------

def test_dog_inherits_and_extends_animal():
    """Dog получает поля Animal и добавляет породу и команды."""
    dog = Dog(" Шарик ", 3, "овчарка")
    assert isinstance(dog, Animal)
    assert (dog.name, dog.age, dog.breed) == ("Шарик", 3, "овчарка")
    assert dog.speak() == "Шарик говорит Гав!"
    assert dog.introduce() == (
        "Собака Шарик, 3 года. Шарик говорит Гав! Порода: овчарка.")


def test_dog_tricks_belong_to_object():
    """Команды у каждой собаки свои и не повторяются."""
    first, second = Dog("Рекс"), Dog("Бобик")
    first.learn("сидеть")
    first.learn("сидеть")
    assert first.tricks == ["сидеть"]
    assert second.tricks == []
    assert "выполняет" in first.perform("сидеть")
    assert "не знает" in second.perform("сидеть")
    assert not hasattr(Animal("Рыбка"), "learn")


def test_polymorphism():
    """Один и тот же вызов speak() даёт голос своего класса."""
    zoo = [Animal("А"), Dog("Б"), Puppy("В"), Cat("Г")]
    assert chorus(zoo) == ["А издаёт звук", "Б говорит Гав!",
                           "В говорит Тяв!", "Г говорит Мяу!"]


def test_class_relations():
    """Цепочка наследования Puppy → Dog → Animal → object."""
    assert class_chain(Puppy) == "Puppy → Dog → Animal → object"
    assert issubclass(Puppy, Dog)
    assert not issubclass(Cat, Dog)
    assert repr(Puppy("Бим", 1)) == "Puppy('Бим', 1)"


@pytest.mark.parametrize("name, age", [("", 1), ("   ", 1), ("Рекс", -1)])
@pytest.mark.parametrize("cls", [Animal, Dog])
def test_parent_constructor_validates(cls, name, age):
    """Проверка из конструктора Animal работает и для Dog."""
    with pytest.raises(ValueError):
        cls(name, age)


# ---------- задание 7: оператор + ----------

def test_money_add():
    """Сложение даёт новый объект и не меняет слагаемые."""
    first, second = Money("1250.40"), Money("749.60")
    total = first + second
    assert total == Money(2000)
    assert (first, second) == (Money("1250.40"), Money("749.60"))
    assert str(total) == "2 000.00 RUB"
    assert Money("0.10") + Money("0.20") == Money("0.30")


def test_money_sum_uses_radd():
    """sum() начинает с нуля, поэтому нужен __radd__."""
    assert sum([Money(1), Money(2), Money("3.5")]) == Money("6.50")
    with pytest.raises(TypeError):
        5 + Money(1)


def test_money_incompatible_operands():
    """Разные валюты — ValueError, чужой тип — TypeError."""
    with pytest.raises(ValueError, match="RUB и USD"):
        Money(1) + Money(1, "usd")
    assert Money(1).__add__("1") is NotImplemented
    with pytest.raises(TypeError):
        Money(1) + "1"


def test_money_rejects_bad_amounts():
    """Нельзя передать float, не число и бесконечность."""
    with pytest.raises(TypeError):
        Money(0.1)
    for wrong in ("abc", "", "Infinity", "NaN"):
        with pytest.raises(ValueError):
            Money(wrong)


def test_money_equality_and_hash():
    """Равные суммы равны и как ключи; валюта учитывается."""
    assert len({Money(5), Money("5.00"), Money(5, "USD")}) == 2
    assert Money(5) != 5
    with pytest.raises(AttributeError):
        Money(5).amount = 10


def test_wallet_add_creates_new_object():
    """Оператор + не меняет исходный кошелёк."""
    wallet = Wallet(Money(100))
    bigger = wallet + Money(5, "USD") + Wallet(Money(50))
    assert str(wallet) == "100.00 RUB"
    assert bigger.contents == [Money(150), Money(5, "USD")]


def test_wallet_iadd_changes_object():
    """Оператор += пополняет тот же объект."""
    wallet = same = Wallet()
    assert str(wallet) == "пусто"
    wallet += Money(10)
    wallet += Wallet(Money(1), Money(2, "EUR"))
    assert wallet is same
    assert wallet.contents == [Money(2, "EUR"), Money(11)]
    with pytest.raises(TypeError):
        wallet += 5


def test_wallet_iadd_itself():
    """Прибавление кошелька к самому себе удваивает суммы."""
    wallet = Wallet(Money(10), Money(3, "USD"))
    wallet += wallet
    assert wallet.contents == [Money(20), Money(6, "USD")]


# ---------- задание 1: книга ----------

def test_book_fields_and_text():
    """Поля очищаются от лишних пробелов, вывод читаемый."""
    book = Book("  Война   и мир ", "Лев Толстой")
    assert (book.title, book.author) == ("Война и мир", "Лев Толстой")
    assert book.info() == "Книга «Война и мир», автор — Лев Толстой"
    assert str(book) == "Лев Толстой. «Война и мир»"
    assert eval(repr(book)) == book


@pytest.mark.parametrize("title, author", [("", "А"), ("Б", " "), ("", "")])
def test_book_requires_title_and_author(title, author):
    """Пустое поле — ValueError."""
    with pytest.raises(ValueError, match="не может быть пустым"):
        Book(title, author)


def test_book_from_string():
    """Книга создаётся из строки; двоеточие в названии сохраняется."""
    book = Book.from_string("Автор: Часть 1: начало")
    assert (book.author, book.title) == ("Автор", "Часть 1: начало")
    with pytest.raises(ValueError, match="Автор: Название"):
        Book.from_string("без разделителя")


def test_book_equality_hash_and_order():
    """Равенство без учёта регистра, множество и сортировка."""
    first = Book("Война и мир", "Лев Толстой")
    second = Book("ВОЙНА И МИР", "лев толстой")
    third = Book("Анна Каренина", "Лев Толстой")
    assert first == second and first is not second
    assert len({first, second, third}) == 2
    assert sorted([first, third]) == [third, first]
    assert first != "Война и мир"


# ---------- задание 6: наследник list ----------

def test_number_list_behaves_like_list():
    """Унаследованные операции list работают."""
    numbers = NumberList([3, 1, 2])
    assert isinstance(numbers, list)
    assert numbers == [3, 1, 2]
    assert (len(numbers), max(numbers), 2 in numbers) == (3, 3, True)
    numbers.sort()
    assert numbers.pop() == 3
    assert repr(numbers) == "NumberList([1, 2])"


def test_number_list_extra_methods():
    """Среднее, медиана, уникальные, порог и части."""
    numbers = NumberList([4, 8, 15, 16, 23, 42, 8])
    assert numbers.mean() == pytest.approx(116 / 7)
    assert numbers.median() == 15
    assert NumberList([1, 2, 3, 10]).median() == 2.5
    assert numbers.unique() == [4, 8, 15, 16, 23, 42]
    assert numbers.above(15) == [16, 23, 42]
    assert list(numbers.chunks(3)) == [[4, 8, 15], [16, 23, 42], [8]]


def test_number_list_keeps_its_type():
    """Срез, +, *, += и copy возвращают NumberList."""
    numbers = NumberList([1, 2, 3])
    alias = numbers
    numbers += [4]
    assert numbers is alias
    results = [numbers[1:], numbers + [5], numbers * 2, 2 * numbers,
               numbers.copy(), numbers.unique(), next(numbers.chunks(2))]
    assert all(type(result) is NumberList for result in results)
    assert type(numbers[0]) is int


@pytest.mark.parametrize("change", [
    lambda items: items.append("5"),
    lambda items: items.insert(0, None),
    lambda items: items.extend([7, "x"]),
    lambda items: items.__iadd__([7, "x"]),
    lambda items: items.__setitem__(0, True),
    lambda items: items.__setitem__(slice(0, 1), [7, "x"]),
    lambda items: items + ["x"],
])
def test_number_list_rejects_non_numbers(change):
    """Нечисловое значение — TypeError, список остаётся прежним."""
    numbers = NumberList([1, 2])
    with pytest.raises(TypeError, match="только числа"):
        change(numbers)
    assert numbers == [1, 2]


def test_number_list_errors():
    """Пустой список, неверный размер части, неверное слагаемое."""
    with pytest.raises(ValueError, match="пуст"):
        NumberList().mean()
    with pytest.raises(ValueError, match="пуст"):
        NumberList().median()
    with pytest.raises(ValueError, match="не меньше 1"):
        list(NumberList([1]).chunks(0))
    with pytest.raises(TypeError):
        NumberList([1]) + (2, 3)


def test_parse_numbers():
    """Строка превращается в числа, целые остаются int."""
    numbers = parse_numbers("4 2,5 -1")
    assert numbers == [4, 2.5, -1]
    assert [type(item) for item in numbers] == [int, float, int]
    for wrong in ("1 два", "nan", "inf"):
        with pytest.raises(ValueError):
            parse_numbers(wrong)


# ---------- задание 8: property ----------

@pytest.mark.parametrize("celsius, fahrenheit, kelvin, state", [
    (0, 32, 273.15, "лёд"),
    (25, 77, 298.15, "вода"),
    (100, 212, 373.15, "пар"),
    (-40, -40, 233.15, "лёд"),
    (ABSOLUTE_ZERO, -459.67, 0, "лёд"),
])
def test_temperature_scales(celsius, fahrenheit, kelvin, state):
    """Запись в любую шкалу даёт одинаковый результат."""
    by_celsius = Temperature(celsius)
    by_fahrenheit, by_kelvin = Temperature(), Temperature()
    by_fahrenheit.fahrenheit = fahrenheit
    by_kelvin.kelvin = kelvin
    for item in (by_celsius, by_fahrenheit, by_kelvin):
        assert item.celsius == pytest.approx(celsius)
        assert item.fahrenheit == pytest.approx(fahrenheit)
        assert item.kelvin == pytest.approx(kelvin)
        assert item.state == state


@pytest.mark.parametrize("name, value, error", [
    ("celsius", -273.16, ValueError), ("fahrenheit", -500, ValueError),
    ("kelvin", -0.01, ValueError), ("celsius", float("nan"), ValueError),
    ("celsius", float("inf"), ValueError), ("celsius", "10", TypeError),
    ("celsius", True, TypeError),
])
def test_temperature_setter_validation(name, value, error):
    """Недопустимое значение отклоняется, старое сохраняется."""
    temperature = Temperature(10)
    with pytest.raises(error):
        setattr(temperature, name, value)
    assert temperature.celsius == 10


def test_temperature_constructor_uses_setter():
    """Конструктор присваивает через setter, поэтому тоже проверяет."""
    with pytest.raises(ValueError):
        Temperature(-300)


def test_temperature_read_only_and_delete():
    """Свойство state нельзя изменить, del сбрасывает celsius."""
    temperature = Temperature(99)
    with pytest.raises(AttributeError):
        temperature.state = "лёд"
    del temperature.celsius
    assert temperature.celsius == 20.0
    assert vars(temperature) == {"_celsius": 20.0}
    assert isinstance(Temperature.celsius, property)


# ---------- запуск заданий и меню ----------

@pytest.mark.parametrize("task", [
    task_1_book, task_5_inheritance, task_6_list_inheritance,
    task_7_operator_plus, task_8_property,
])
def test_tasks_run_with_default_input(monkeypatch, capsys, task):
    """Каждое задание отрабатывает со значениями по умолчанию."""
    monkeypatch.setattr("builtins.input", lambda _prompt: "")
    task.main()
    assert "Задание" in capsys.readouterr().out


def test_tasks_repeat_wrong_input(monkeypatch, capsys):
    """Неверная сумма и неверный список чисел запрашиваются снова."""
    feed_input(monkeypatch, "сто", "100", "50")
    task_7_operator_plus.main()
    assert "некорректная сумма" in capsys.readouterr().out
    feed_input(monkeypatch, "1 два", "1 2 3")
    task_6_list_inheritance.main()
    assert "Повторите ввод" in capsys.readouterr().out


def test_main_menu(monkeypatch, capsys):
    """Меню запускает задание, сообщает об ошибке и выходит по 0."""
    feed_input(monkeypatch, "9", "3", "", "", "0")
    main.main()
    output = capsys.readouterr().out
    assert "Нет такого пункта" in output
    assert "Книга «Евгений Онегин»" in output
    assert "Выход из программы." in output
