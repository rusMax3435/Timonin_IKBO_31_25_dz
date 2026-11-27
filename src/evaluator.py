"""Вычисление констант и константных выражений."""
from lark.visitors import Interpreter

from .errors import ConfigError

_PAIR_TYPES = (float, str, list)


def add_values(left, right):
    """Складывает числа, конкатенирует строки или массивы."""
    for kind in _PAIR_TYPES:
        if isinstance(left, kind) and isinstance(right, kind):
            return left + right
    raise ConfigError("операция '+' требует однотипных операндов")


def sort_value(value):
    """Сортирует массив чисел или строк по возрастанию."""
    if not isinstance(value, list):
        raise ConfigError("sort() принимает только массив")
    try:
        return sorted(value)
    except TypeError as exc:
        raise ConfigError("элементы массива нельзя сравнить") from exc


FUNCTIONS = {"sort": sort_value}


class Evaluator(Interpreter):
    """Обходит дерево разбора и вычисляет значения констант."""

    def __init__(self):
        """Создаёт пустое окружение констант."""
        self.values = {}

    def start(self, tree):
        """Выполняет программу и возвращает словарь значений."""
        self.visit_children(tree)
        return self.values

    def def_stmt(self, tree):
        """Обрабатывает объявление def имя := значение."""
        token = tree.children[0]
        name = str(token)
        if name in self.values:
            message = f"константа '{name}' уже объявлена"
            raise ConfigError(f"строка {token.line}: {message}")
        self.values[name] = self.visit(tree.children[1])

    def number(self, tree):
        """Преобразует литерал числа в значение float."""
        return float(tree.children[0])

    def string(self, tree):
        """Возвращает строку без внешних кавычек."""
        return tree.children[0][1:-1]

    def array(self, tree):
        """Вычисляет элементы массива по порядку."""
        return [self.visit(child) for child in tree.children]

    def calc(self, tree):
        """Вычисляет константное выражение |...|."""
        return self.visit(tree.children[0])

    def add(self, tree):
        """Выполняет сложение двух операндов."""
        left = self.visit(tree.children[0])
        right = self.visit(tree.children[1])
        return add_values(left, right)

    def ref(self, tree):
        """Возвращает значение ранее объявленной константы."""
        token = tree.children[0]
        if token not in self.values:
            message = f"неизвестная константа '{token}'"
            raise ConfigError(f"строка {token.line}: {message}")
        return self.values[token]

    def call(self, tree):
        """Вызывает встроенную функцию над аргументом."""
        token = tree.children[0]
        name = str(token)
        if name not in FUNCTIONS:
            message = f"неизвестная функция '{name}'"
            raise ConfigError(f"строка {token.line}: {message}")
        return FUNCTIONS[name](self.visit(tree.children[1]))