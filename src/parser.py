"""Синтаксический разбор языка с помощью библиотеки Lark."""
from pathlib import Path

from lark import Lark
from lark.exceptions import UnexpectedInput

from .errors import ConfigSyntaxError

_GRAMMAR_FILE = Path(__file__).with_name("grammar.lark")


def build_parser():
    """Создаёт LALR-парсер из файла грамматики."""
    grammar = _GRAMMAR_FILE.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr")


_PARSER = build_parser()


def parse(text):
    """Разбирает текст и возвращает дерево разбора."""
    try:
        return _PARSER.parse(text)
    except UnexpectedInput as exc:
        detail = str(exc).splitlines()[0]
        raise ConfigSyntaxError(detail, exc.line, exc.column) from exc