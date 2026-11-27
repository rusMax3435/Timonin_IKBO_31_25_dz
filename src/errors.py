"""Типы ошибок учебного конфигурационного языка."""


class ConfigError(Exception):
    """Ошибка трансляции: синтаксис или вычисление."""


class ConfigSyntaxError(ConfigError):
    """Синтаксическая ошибка с позицией во входном тексте."""

    def __init__(self, message, line=None, column=None):
        """Сохраняет сообщение и позицию ошибки."""
        self.line = line
        self.column = column
        super().__init__(self._format(message, line, column))

    @staticmethod
    def _format(message, line, column):
        """Собирает текст ошибки с номером строки и столбца."""
        if line is None:
            return message
        place = f"строка {line}"
        if column is not None:
            place += f", столбец {column}"
        return f"{place}: {message}"