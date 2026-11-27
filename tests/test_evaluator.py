"""Тесты вычисления констант и выражений."""
import tomllib

import pytest

from src.errors import ConfigError
from src.translator import translate


def load(text):
    """Транслирует текст и разбирает результат как TOML."""
    return tomllib.loads(translate(text))


def test_number_addition():
    """Сложение чисел выполняется на этапе трансляции."""
    assert load("def A := |1.5 + 2.|") == {"A": 3.5}


def test_chain_addition():
    """Цепочка сложений вычисляется слева направо."""
    assert load("def A := |1. + 2. + 3.|") == {"A": 6.0}


def test_parentheses():
    """Скобки группируют операнды."""
    assert load("def A := |(1. + 2.) + 4.|") == {"A": 7.0}


def test_constant_reference():
    """Имя в выражении ссылается на константу."""
    text = "def A := 2.\ndef B := |A + 1.|"
    assert load(text) == {"A": 2.0, "B": 3.0}


def test_reference_without_operation():
    """Выражение может состоять из одного имени."""
    text = "def A := [1.]\ndef B := |A|"
    assert load(text) == {"A": [1.0], "B": [1.0]}


def test_string_concatenation():
    """Сложение строк конкатенирует их."""
    assert load("def S := |'a' + 'b'|") == {"S": "ab"}


def test_array_concatenation():
    """Сложение массивов конкатенирует их."""
    assert load("def A := |[1.] + [2., 3.]|") == {"A": [1.0, 2.0, 3.0]}


def test_sort_numbers():
    """sort() упорядочивает числа."""
    assert load("def A := |sort([3., 1., 2.])|") == {"A": [1.0, 2.0, 3.0]}


def test_sort_strings():
    """sort() упорядочивает строки."""
    assert load("def A := |sort(['b', 'a'])|") == {"A": ["a", "b"]}


def test_sort_reference():
    """sort() принимает константу-массив."""
    text = "def A := [2., 1.]\ndef B := |sort(A)|"
    assert load(text)["B"] == [1.0, 2.0]


def test_sort_nested_expression():
    """Аргумент sort() может быть выражением."""
    assert load("def A := |sort([2.] + [1.])|") == {"A": [1.0, 2.0]}


def test_calc_inside_array():
    """Выражения допустимы как элементы массива."""
    text = "def A := [|1. + 1.|, [|2. + 2.|]]"
    assert load(text) == {"A": [2.0, [4.0]]}


def test_unknown_constant_rejected():
    """Ссылка на необъявленное имя — ошибка."""
    with pytest.raises(ConfigError) as info:
        translate("def A := |B + 1.|")
    assert "B" in str(info.value)


def test_forward_reference_rejected():
    """Константа должна быть объявлена раньше."""
    with pytest.raises(ConfigError):
        translate("def A := |B|\ndef B := 1.")


def test_duplicate_rejected():
    """Повторное объявление запрещено."""
    with pytest.raises(ConfigError):
        translate("def A := 1.\ndef A := 2.")


def test_type_mismatch_rejected():
    """Нельзя складывать число и строку."""
    with pytest.raises(ConfigError):
        translate("def A := |1. + 'x'|")


def test_sort_requires_array():
    """sort() от числа — ошибка."""
    with pytest.raises(ConfigError):
        translate("def A := |sort(1.)|")


def test_sort_mixed_rejected():
    """Несравнимые элементы дают ошибку."""
    with pytest.raises(ConfigError):
        translate("def A := |sort([1., 'x'])|")


def test_unknown_function_rejected():
    """Неизвестная функция даёт ошибку."""
    with pytest.raises(ConfigError):
        translate("def A := |foo([1.])|")


def test_sort_empty_array():
    """sort() от пустого массива допустим."""
    assert load("def A := |sort([])|") == {"A": []}


def test_empty_program():
    """Пустая программа даёт пустой TOML."""
    assert translate("") == ""