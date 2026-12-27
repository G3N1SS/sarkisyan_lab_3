"""Задание 1 (средней сложности): класс «Книга».

Класс Book хранит два поля — название и автора. Конструктор
проверяет значения, метод info описывает книгу, а специальные методы
определяют вывод (__str__, __repr__) и сравнение (__eq__, __hash__):
благодаря им одинаковые книги равны и не повторяются в множестве.
Метод класса from_string — второй способ создать книгу, из строки.
"""

from lab_utils import plural_ru, print_title, read_text

BOOK_FORMS = ("книга", "книги", "книг")


class Book:
    """Книга с названием и автором."""

    def __init__(self, title: str, author: str) -> None:
        """Сохранить название и автора; пустые строки запрещены."""
        self.title = self._clean(title, "название")
        self.author = self._clean(author, "автор")

    @staticmethod
    def _clean(value: str, field: str) -> str:
        """Убрать лишние пробелы и проверить, что поле заполнено."""
        cleaned = " ".join(value.split())
        if not cleaned:
            raise ValueError(f"поле «{field}» не может быть пустым")
        return cleaned

    @classmethod
    def from_string(cls, text: str) -> "Book":
        """Создать книгу из строки вида «Автор: Название»."""
        author, separator, title = text.partition(":")
        if not separator:
            raise ValueError("ожидается строка вида «Автор: Название»")
        return cls(title, author)

    def info(self) -> str:
        """Вернуть описание книги для пользователя."""
        return f"Книга «{self.title}», автор — {self.author}"

    def _key(self) -> tuple[str, str]:
        """Ключ сравнения: автор и название без учёта регистра."""
        return self.author.casefold(), self.title.casefold()

    def __str__(self) -> str:
        """Вернуть короткую запись: Автор. «Название»."""
        return f"{self.author}. «{self.title}»"

    def __repr__(self) -> str:
        """Вернуть запись, по которой объект можно создать заново."""
        return f"Book({self.title!r}, {self.author!r})"

    def __eq__(self, other: object) -> bool:
        """Книги равны, если совпадают автор и название."""
        if not isinstance(other, Book):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: "Book") -> bool:
        """Порядок для sorted: по автору, затем по названию."""
        if not isinstance(other, Book):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        """Равные книги имеют равный хэш (нужно для set и dict).

        Хэш зависит от полей, поэтому книгу, уже лежащую в множестве
        или словаре, менять нельзя.
        """
        return hash(self._key())


SHELF = (
    "Лев Толстой: Война и мир",
    "Михаил Булгаков: Мастер и Маргарита",
    "Лев Толстой: Анна Каренина",
    "лев толстой: война и мир",
)


def main() -> None:
    """Создать книгу по вводу пользователя и показать методы класса."""
    print_title("Задание 1. Класс «Книга»")
    title = read_text("Название (Enter = Евгений Онегин): ",
                      "Евгений Онегин")
    author = read_text("Автор (Enter = Александр Пушкин): ",
                       "Александр Пушкин")
    book = Book(title, author)

    print("\n1) Поля и методы объекта:")
    print(f"   book.title  = {book.title}")
    print(f"   book.author = {book.author}")
    print(f"   book.info() = {book.info()}")
    print(f"   str(book)   = {book}")
    print(f"   repr(book)  = {book!r}")

    print("\n2) Конструктор проверяет данные:")
    try:
        Book("   ", "Александр Пушкин")
    except ValueError as error:
        print(f"   Book('   ', ...) -> ValueError: {error}")

    print("\n3) Создание из строки (classmethod from_string):")
    books = [Book.from_string(line) for line in SHELF]
    for number, item in enumerate(books, start=1):
        print(f"   {number}. {item}")

    print("\n4) Сравнение по содержимому:")
    print(f"   books[0] == books[3] -> {books[0] == books[3]}, "
          f"books[0] is books[3] -> {books[0] is books[3]}")
    unique = sorted(set(books))
    word = plural_ru(len(unique), BOOK_FORMS)
    print(f"   без повторов (set) {len(unique)} {word}, "
          "по алфавиту (sorted):")
    for item in unique:
        print(f"   - {item}")


if __name__ == "__main__":
    main()
