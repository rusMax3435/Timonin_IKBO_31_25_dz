"""Тесты удаления комментариев."""
import pytest

from src.comments import strip_comments
from src.errors import ConfigSyntaxError
from src.translator import translate


def test_line_comment_removed():
    """Строка C ... не влияет на разбор."""
    text = "C заголовок\ndef A := 1.\n"
    assert translate(text) == "A = 1.0\n"


def test_line_comment_with_indent():
    """Комментарий C допускает ведущие пробелы."""
    assert strip_comments("   C хвост\n").strip() == ""


def test_name_starting_with_c_is_not_comment():
    """Имя Cat не считается комментарием."""
    text = "def Cat := 2.\ndef B := |Cat + 1.|\n"
    assert "B = 3.0" in translate(text)


def test_block_comment_removed():
    """Многострочный комментарий { } удаляется."""
    text = "def A := { пояснение } 1.\n"
    assert translate(text) == "A = 1.0\n"


def test_multiline_block_keeps_line_numbers():
    """Номера строк после блока не смещаются."""
    text = "def A := 1.\n{ раз\nдва }\ndef B := 2.\n"
    assert "B = 2.0" in translate(text)


def test_unterminated_block_reported():
    """Незакрытый блок даёт ошибку с номером строки."""
    with pytest.raises(ConfigSyntaxError) as info:
        strip_comments("def A := 1.\n{ нет конца")
    assert "строка 2" in str(info.value)


def test_nested_blocks_rejected():
    """Вложенные блоки не поддерживаются."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A := { a { b } c } 1.")


def test_markers_inside_string_kept():
    """Маркеры комментариев внутри строки сохраняются."""
    text = "def S := 'C { текст'\n"
    assert 'S = "C { текст"' in translate(text)


def test_unterminated_string_reported():
    """Незакрытая строка даёт ошибку."""
    with pytest.raises(ConfigSyntaxError):
        strip_comments("def S := 'abc\n")