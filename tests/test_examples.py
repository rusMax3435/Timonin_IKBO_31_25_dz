"""Тесты примеров конфигураций из разных предметных областей."""
import tomllib
from pathlib import Path

from src.translator import translate

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def load_example(name):
    """Транслирует пример и разбирает результат как TOML."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    return tomllib.loads(translate(text))


def test_game_server_example():
    """Пример игрового сервера транслируется корректно."""
    data = load_example("game_server.conf")
    assert data["query_port"] == data["port"] + 1.0
    assert data["ports"] == [data["port"], data["query_port"]]
    assert data["map_cycle"] == sorted(data["map_cycle"])


def test_greenhouse_example():
    """Пример теплицы транслируется корректно."""
    data = load_example("greenhouse.conf")
    assert data["schedule"] == sorted(data["schedule"])
    assert data["label"] == "A-1"