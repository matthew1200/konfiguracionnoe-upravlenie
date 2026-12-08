"""Синтаксический разбор Lark и вычисление констант."""

from decimal import (
    Context,
    Decimal,
    DecimalException,
    DivisionByZero,
    localcontext,
)
from pathlib import Path

import tomli_w
from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError

from .operations import apply_operation

GRAMMAR = Path(__file__).with_name("variant20.lark")
PARSER = Lark.open(
    str(GRAMMAR), parser="lalr", propagate_positions=True,
)
DECIMAL_PRECISION = 28


class ConfigError(ValueError):
    """Ошибка исходной конфигурации с координатами."""


def located(position, message):
    """Сформировать ошибку с указанием строки и столбца."""
    return ConfigError(
        f"строка {position.line}, столбец {position.column}: {message}"
    )


def parse(source):
    """Разобрать документ и проверить пробелы между значениями."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as error:
        if getattr(error, "token", None) == "$END":
            line = source.count("\n") + 1
            column = len(source.rsplit("\n", 1)[-1]) + 1
            raise ConfigError(
                f"строка {line}, столбец {column}: неожиданный конец ввода"
            ) from error
        context = error.get_context(source).rstrip()
        raise located(error, f"синтаксическая ошибка\n{context}") from error

    for node in tree.iter_subtrees():
        if node.data in {"array", "unary", "binary"}:
            verify_separation(node.children)
    return tree


def verify_separation(children):
    """Потребовать пробельный разделитель соседних частей."""
    positions = [getattr(child, "meta", child) for child in children]
    for previous, current in zip(positions, positions[1:]):
        if previous.end_pos == current.start_pos:
            raise located(current, "между частями нужен пробел")


@v_args(inline=True)
class Evaluator(Transformer):
    """Вычисляет узлы слева направо и хранит константы документа."""

    def __init__(self):
        """Создать отдельное окружение для каждого документа."""
        super().__init__()
        self.constants = {}

    def start(self, *parts):
        """Использовать последний узел как корневое значение."""
        root = parts[-1]
        return root if isinstance(root, dict) else {"value": root}

    def declaration(self, name, value):
        """Сохранить вычисленную константу."""
        if name in self.constants:
            raise located(name, f"повторное объявление константы {name}")
        self.constants[name] = value

    def lookup(self, name):
        """Получить объявленную выше константу."""
        if name not in self.constants:
            raise located(name, f"неизвестная константа {name}")
        return self.constants[name]

    reference = lookup

    def decimal(self, token):
        """Преобразовать литерал в десятичное число."""
        return Decimal(token)

    integer = decimal

    def string(self, token):
        """Снять префикс и кавычки со строки."""
        return token[2:-1]

    def array(self, *values):
        """Сохранить порядок элементов массива."""
        return list(values)

    def entry(self, name, value):
        """Вернуть пару ключа и вычисленного значения."""
        return name, value

    def dictionary(self, *entries):
        """Собрать словарь с проверкой уникальности ключей."""
        result = {}
        for name, value in entries:
            if name in result:
                raise located(name, f"повторный ключ {name}")
            result[str(name)] = value
        return result

    def binary(self, operation, *operands):
        """Вычислить операцию с диагностикой."""
        try:
            return apply_operation(operation, operands)
        except DivisionByZero as error:
            raise located(operation, "деление на ноль") from error
        except (ValueError, DecimalException) as error:
            raise located(operation, str(error)) from error

    unary = binary


def convert(source):
    """Преобразовать полный исходный документ в текст TOML."""
    try:
        with localcontext(Context(prec=DECIMAL_PRECISION)):
            data = Evaluator().transform(parse(source))
        return tomli_w.dumps(data)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from error
        raise
    except RecursionError as error:
        raise ConfigError("слишком большая глубина вложенности") from error
