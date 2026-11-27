"""Тесты синтаксиса значений и объявлений."""
import tomllib

import pytest

from src.errors import ConfigSyntaxError
from src.translator import translate


def test_integer_part_only_number():
    """Число вида 123. допустимо."""
    assert translate("def A := 123.") == "A = 123.0\n"


def test_fractional_number():
    """Число с дробной частью допустимо."""
    assert translate("def A := 0.25") == "A = 0.25\n"


def test_number_without_dot_rejected():
    """Целое без точки не является числом."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A := 42")


def test_leading_dot_rejected():
    """Число без целой части недопустимо."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A := .5")


def test_string_value():
    """Строка в одинарных кавычках допустима."""
    assert translate("def S := 'привет'") == 'S = "привет"\n'


def test_empty_array():
    """Пустой массив допустим."""
    assert translate("def A := []") == "A = []\n"


def test_nested_arrays():
    """Массивы вкладываются друг в друга."""
    data = tomllib.loads(translate("def A := [1., [2., [3.]], 'x']"))
    assert data == {"A": [1.0, [2.0, [3.0]], "x"]}


def test_trailing_comma_rejected():
    """Запятая перед ] недопустима."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A := [1.,]")


def test_missing_assign_rejected():
    """Без := объявление неверно."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A 1.")


def test_bad_name_rejected():
    """Имя не может начинаться с цифры."""
    with pytest.raises(ConfigSyntaxError):
        translate("def 1abc := 1.")


def test_underscore_name():
    """Имена могут начинаться с подчёркивания."""
    assert translate("def _x1 := 1.") == "_x1 = 1.0\n"


def test_unknown_symbol_rejected():
    """Посторонний символ даёт ошибку."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A := @")


def test_empty_expression_rejected():
    """Пустое выражение || недопустимо."""
    with pytest.raises(ConfigSyntaxError):
        translate("def A := ||")


def test_error_position_reported():
    """Ошибка содержит номер строки."""
    with pytest.raises(ConfigSyntaxError) as info:
        translate("def A := 1.\ndef B := ?")
    assert "строка 2" in str(info.value)