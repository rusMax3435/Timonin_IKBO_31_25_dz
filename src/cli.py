"""Интерфейс командной строки транслятора."""
import argparse
import sys

from .errors import ConfigError
from .translator import translate


def build_arg_parser():
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="educonf",
        description="Транслятор учебного языка конфигураций в TOML.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="путь к файлу на учебном конфигурационном языке",
    )
    return parser


def read_source(path):
    """Читает входной файл в кодировке UTF-8."""
    with open(path, encoding="utf-8") as stream:
        return stream.read()


def main(argv=None):
    """Читает файл, печатает TOML; ошибки — в stderr, код 1."""
    args = build_arg_parser().parse_args(argv)
    try:
        result = translate(read_source(args.input))
    except ConfigError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as exc:
        print(f"Ошибка чтения файла: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(result)
    return 0