"""Удаление комментариев с сохранением позиций символов."""
import re

from .errors import ConfigSyntaxError

_SCAN = re.compile(
    r"(?P<string>'[^'\n]*')"
    r"|(?P<open_string>'[^'\n]*$)"
    r"|(?P<line>^[ \t]*C(?:[ \t][^\n]*)?$)"
    r"|(?P<block>\{[^}]*\})"
    r"|(?P<open_block>\{)",
    re.MULTILINE,
)

_OPEN_ERRORS = {
    "open_string": "незакрытая строка",
    "open_block": "незакрытый комментарий '{'",
}


def _blank(text):
    """Заменяет символы пробелами, сохраняя переводы строк."""
    return "".join(ch if ch in "\r\n" else " " for ch in text)


def _line_of(text, position):
    """Вычисляет номер строки по смещению в тексте."""
    return text.count("\n", 0, position) + 1


def strip_comments(text):
    """Удаляет комментарии C... и {...}, не смещая позиции."""
    parts = []
    last = 0
    for match in _SCAN.finditer(text):
        parts.append(text[last:match.start()])
        kind = match.lastgroup
        if kind == "string":
            parts.append(match.group())
        elif kind in ("line", "block"):
            parts.append(_blank(match.group()))
        else:
            line = _line_of(text, match.start())
            raise ConfigSyntaxError(_OPEN_ERRORS[kind], line)
        last = match.end()
    parts.append(text[last:])
    return "".join(parts)