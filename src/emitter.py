"""Формирование выходного текста в формате TOML."""
import tomli_w


def to_toml(values):
    """Сериализует словарь значений в текст TOML."""
    return tomli_w.dumps(values)