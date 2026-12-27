"""Задание 7 (средней сложности): перегрузка оператора +.

Выражение a + b Python превращает в вызов a.__add__(b). Если метод
вернул NotImplemented, пробуется b.__radd__(a), а если и он не
подошёл — возникает TypeError. Класс Money показывает __add__
и __radd__ (он нужен функции sum, которая начинает с нуля), класс
Wallet — разницу между + (создаёт новый объект) и += (метод
__iadd__ изменяет существующий).

Суммы хранятся в Decimal: у float 0.1 + 0.2 != 0.3.
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from lab_utils import print_title, read_text

CENT = Decimal("0.01")


class Money:
    """Неизменяемая денежная сумма в одной валюте."""

    def __init__(self, amount: Decimal | int | str,
                 currency: str = "RUB") -> None:
        """Сохранить сумму, округлив её до копеек."""
        if isinstance(amount, float):
            raise TypeError("передайте сумму строкой или Decimal: "
                            "float хранит десятичные дроби неточно")
        try:
            value = Decimal(amount).quantize(CENT, ROUND_HALF_UP)
        except InvalidOperation:
            raise ValueError(f"некорректная сумма: {amount!r}") from None
        if not value.is_finite():
            raise ValueError(f"некорректная сумма: {amount!r}")
        self._amount = value
        self._currency = currency.upper()

    @property
    def amount(self) -> Decimal:
        """Сумма (только чтение)."""
        return self._amount

    @property
    def currency(self) -> str:
        """Код валюты (только чтение)."""
        return self._currency

    def __add__(self, other: object) -> "Money":
        """Сложить две суммы: self + other создаёт новый объект."""
        if not isinstance(other, Money):
            return NotImplemented
        if other.currency != self.currency:
            raise ValueError(f"нельзя сложить {self.currency} "
                             f"и {other.currency}")
        return Money(self.amount + other.amount, self.currency)

    def __radd__(self, other: object) -> "Money":
        """Обработать other + self; sum() начинает сложение с нуля."""
        if isinstance(other, int) and other == 0:
            return self
        return NotImplemented

    def __eq__(self, other: object) -> bool:
        """Суммы равны, если совпадают и число, и валюта."""
        if not isinstance(other, Money):
            return NotImplemented
        return ((self.amount, self.currency)
                == (other.amount, other.currency))

    def __hash__(self) -> int:
        """Равные суммы имеют равный хэш."""
        return hash((self.amount, self.currency))

    def __repr__(self) -> str:
        """Вернуть запись вида Money('10.50', 'RUB')."""
        return f"Money('{self.amount}', {self.currency!r})"

    def __str__(self) -> str:
        """Вернуть сумму для вывода: 1 234.50 RUB."""
        return f"{self.amount:,} {self.currency}".replace(",", " ")


class Wallet:
    """Изменяемый кошелёк: по одной сумме на каждую валюту."""

    def __init__(self, *items: Money) -> None:
        """Создать кошелёк и положить в него суммы."""
        self._sums: dict[str, Money] = {}
        for money in items:
            self._put(money)

    def _put(self, money: Money) -> None:
        """Прибавить сумму к той же валюте или завести новую."""
        current = self._sums.get(money.currency)
        self._sums[money.currency] = (
            money if current is None else current + money)

    @property
    def contents(self) -> list[Money]:
        """Список сумм, упорядоченный по коду валюты."""
        return [self._sums[code] for code in sorted(self._sums)]

    @staticmethod
    def _items_of(other: object) -> list[Money] | None:
        """Вернуть слагаемые из Money или Wallet, иначе None."""
        if isinstance(other, Money):
            return [other]
        if isinstance(other, Wallet):
            return other.contents
        return None

    def __add__(self, other: object) -> "Wallet":
        """Вернуть новый кошелёк; исходные не меняются."""
        items = self._items_of(other)
        if items is None:
            return NotImplemented
        return Wallet(*self.contents, *items)

    def __iadd__(self, other: object) -> "Wallet":
        """Пополнить этот же кошелёк: wallet += money."""
        items = self._items_of(other)
        if items is None:
            return NotImplemented
        for money in items:
            self._put(money)
        return self

    def __repr__(self) -> str:
        """Вернуть запись вида Wallet(Money('5.00', 'USD'))."""
        return f"Wallet({', '.join(map(repr, self.contents))})"

    def __str__(self) -> str:
        """Перечислить суммы через запятую."""
        return ", ".join(map(str, self.contents)) or "пусто"


def read_money(prompt: str, default: str) -> Money:
    """Запрашивать сумму, пока ввод не станет корректным."""
    while True:
        raw = read_text(prompt, default)
        try:
            return Money(raw.replace(",", ".").replace(" ", ""))
        except ValueError:
            print(f"Ошибка: «{raw}» — некорректная сумма, "
                  "повторите ввод.")


def main() -> None:
    """Показать сложение денег и кошельков."""
    print_title("Задание 7. Перегрузка оператора +")
    first = read_money("Первая сумма, руб. (Enter = 1250.40): ", "1250.40")
    second = read_money("Вторая сумма, руб. (Enter = 749.60): ", "749.60")

    print("\n1) __add__ — сложение двух объектов:")
    print(f"   {first} + {second} = {first + second}")
    print(f"   то же без оператора: {first.__add__(second)}")
    print(f"   Money('0.10') + Money('0.20') = "
          f"{Money('0.10') + Money('0.20')}, а 0.1 + 0.2 = {0.1 + 0.2}")

    print("\n2) __radd__ — sum() начинает с 0 + Money:")
    prices = [first, second, Money(100)]
    print(f"   sum([{', '.join(map(str, prices))}]) = {sum(prices)}")

    print("\n3) Несовместимые операнды:")
    try:
        first + Money(5, "USD")
    except ValueError as error:
        print(f"   RUB + USD -> ValueError: {error}")
    try:
        first + "100"
    except TypeError as error:
        print(f"   Money + str -> TypeError: {error}")

    print("\n4) + создаёт новый кошелёк, += изменяет существующий:")
    wallet = Wallet(first)
    same = wallet
    bigger = wallet + Money(5, "USD")
    print(f"   bigger = wallet + 5 USD -> bigger: {bigger}")
    print(f"   wallet не изменился: {wallet}")
    wallet += second
    print(f"   wallet += {second} -> {wallet}")
    print(f"   это тот же объект: wallet is same -> {wallet is same}")


if __name__ == "__main__":
    main()
