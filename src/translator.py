"""Полный цикл трансляции: исходный текст -> TOML."""
from .comments import strip_comments
from .emitter import to_toml
from .evaluator import Evaluator
from .parser import parse


def translate(text):
    """Преобразует текст конфигурационного языка в TOML."""
    tree = parse(strip_comments(text))
    values = Evaluator().visit(tree)
    return to_toml(values)