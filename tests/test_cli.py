"""Тесты командной строки."""
import pytest

from src.cli import main


def write(tmp_path, text):
    """Создаёт входной файл и возвращает его путь."""
    path = tmp_path / "input.conf"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_stdout_toml(tmp_path, capsys):
    """TOML печатается в стандартный вывод."""
    path = write(tmp_path, "def A := 1.")
    code = main(["-i", path])
    out = capsys.readouterr()
    assert not code
    assert out.out == "A = 1.0\n"
    assert out.err == ""


def test_missing_file(tmp_path, capsys):
    """Отсутствующий файл даёт ошибку и ненулевой код."""
    code = main(["-i", str(tmp_path / "нет.conf")])
    assert code
    assert "Ошибка" in capsys.readouterr().err


def test_syntax_error_reported(tmp_path, capsys):
    """Синтаксическая ошибка попадает в stderr."""
    path = write(tmp_path, "def A := 42")
    code = main(["-i", path])
    assert code
    assert "строка 1" in capsys.readouterr().err


def test_input_key_required():
    """Без ключа -i программа завершается с ошибкой."""
    with pytest.raises(SystemExit):
        main([])