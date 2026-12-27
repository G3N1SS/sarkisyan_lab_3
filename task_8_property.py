"""Задание 8 (повышенной сложности): класс с использованием property.

property превращает методы в «умный» атрибут: снаружи пишут
t.celsius = 25, а внутри срабатывает проверка. Класс Temperature
хранит одно значение (градусы Цельсия) в «внутреннем» поле _celsius:
  * celsius — чтение, запись с проверкой и удаление (сброс);
  * fahrenheit и kelvin — вычисляемые свойства: значение не хранится,
    а пересчитывается, запись меняет celsius;
  * state — свойство только для чтения (без setter).
Поэтому шкалы не могут разойтись между собой, а температуру ниже
абсолютного нуля нельзя задать ни через одну из них.
"""

from lab_utils import print_title, read_float

ABSOLUTE_ZERO = -273.15
DEFAULT_CELSIUS = 20.0
PRECISION = 6


class Temperature:
    """Температура в трёх шкалах, связанных свойствами."""

    def __init__(self, celsius: float = DEFAULT_CELSIUS) -> None:
        """Задать температуру: присваивание идёт через setter."""
        self.celsius = celsius

    @property
    def celsius(self) -> float:
        """Градусы Цельсия."""
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        """Проверить значение и сохранить его."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("температура должна быть числом")
        value = round(float(value), PRECISION)
        # Условие записано через not, чтобы отклонить и NaN.
        if not ABSOLUTE_ZERO <= value < float("inf"):
            raise ValueError(f"температура {value} °C недопустима: "
                             f"минимум {ABSOLUTE_ZERO} °C")
        self._celsius = value

    @celsius.deleter
    def celsius(self) -> None:
        """Сбросить температуру к значению по умолчанию."""
        self._celsius = DEFAULT_CELSIUS

    @property
    def fahrenheit(self) -> float:
        """Градусы Фаренгейта (вычисляются по celsius)."""
        return round(self.celsius * 9 / 5 + 32, PRECISION)

    @fahrenheit.setter
    def fahrenheit(self, value: float) -> None:
        """Пересчитать в градусы Цельсия; проверку делает celsius."""
        self.celsius = (value - 32) * 5 / 9

    @property
    def kelvin(self) -> float:
        """Кельвины (вычисляются по celsius)."""
        return round(self.celsius - ABSOLUTE_ZERO, PRECISION)

    @kelvin.setter
    def kelvin(self, value: float) -> None:
        """Пересчитать в градусы Цельсия; проверку делает celsius."""
        self.celsius = value + ABSOLUTE_ZERO

    @property
    def state(self) -> str:
        """Состояние воды при нормальном давлении (только чтение)."""
        if self.celsius <= 0:
            return "лёд"
        if self.celsius < 100:
            return "вода"
        return "пар"

    def __str__(self) -> str:
        """Вывести температуру во всех шкалах."""
        return (f"{self.celsius:.2f} °C = {self.fahrenheit:.2f} °F = "
                f"{self.kelvin:.2f} K ({self.state})")

    def __repr__(self) -> str:
        """Вернуть запись вида Temperature(20.0)."""
        return f"Temperature({self.celsius})"


def main() -> None:
    """Показать чтение, запись, проверку и удаление свойств."""
    print_title("Задание 8. Класс с использованием property")
    value = read_float("Температура, °C (от -273.15, Enter = 25): ",
                       ABSOLUTE_ZERO, default=25.0)
    temperature = Temperature(value)

    print("\n1) Чтение свойств — без скобок, как обычных полей:")
    print("  ", temperature)

    print("\n2) Запись в любую шкалу меняет остальные:")
    temperature.fahrenheit = 212
    print("   fahrenheit = 212 ->", temperature)
    temperature.kelvin = 0
    print("   kelvin = 0       ->", temperature)

    print("\n3) Setter проверяет значение:")
    for name, wrong in (("celsius", -300), ("kelvin", -1),
                        ("celsius", "тепло")):
        try:
            setattr(temperature, name, wrong)
        except (TypeError, ValueError) as error:
            print(f"   {name} = {wrong!r} -> "
                  f"{type(error).__name__}: {error}")
    print(f"   значение не изменилось: {temperature!r}")

    print("\n4) Свойство без setter доступно только для чтения:")
    try:
        temperature.state = "пар"
    except AttributeError as error:
        print(f"   state = 'пар' -> AttributeError: {error}")

    print("\n5) Удаление (deleter) сбрасывает значение:")
    del temperature.celsius
    print("   del temperature.celsius ->", temperature)

    print("\n6) Как это устроено:")
    print("   в объекте хранится только", vars(temperature))
    print("   Temperature.celsius — объект класса",
          type(Temperature.celsius).__name__)


if __name__ == "__main__":
    main()
