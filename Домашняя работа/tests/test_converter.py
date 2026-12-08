"""Проверки грамматики, вычисления и трёх примеров."""

import tomllib
import unittest
from decimal import Decimal
from pathlib import Path

from src.converter import ConfigError, convert

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read_config(source):
    """Проверить синтаксис TOML и сохранить точность чисел."""
    return tomllib.loads(convert(source), parse_float=Decimal)


def read_example(name):
    """Преобразовать пример из файла."""
    return read_config((EXAMPLES / f"{name}.cfg").read_text(encoding="utf-8"))


class ConverterTests(unittest.TestCase):
    """Позитивные и негативные проверки языка."""

    def test_decimals(self):
        """Принять числа с целой частью и без неё."""
        self.assertEqual(read_config(".125"), {"value": Decimal(".125")})
        self.assertEqual(read_config("00.50"), {"value": Decimal("0.50")})

    def test_string(self):
        """Сохранить кириллицу, обратную косую черту и табуляцию."""
        source = '@"Путь C:\\tmp\tготов"'
        self.assertEqual(read_config(source), {"value": "Путь C:\\tmp\tготов"})
        self.assertEqual(read_config('@""'), {"value": ""})

    def test_nested_collections(self):
        """Преобразовать массивы и словари произвольного состава."""
        source = """{ Nest_1 -> '( 1.0 @"x" { a -> '( {} '() ). } ). }"""
        expected = {"Nest_1": [Decimal("1.0"), "x", {"a": [{}, []]}]}
        self.assertEqual(read_config(source), expected)

    def test_empty_root_collections(self):
        """Обработать пустой словарь и пустой массив."""
        self.assertEqual(read_config("{}"), {})
        self.assertEqual(read_config("'()"), {"value": []})

    def test_binary_operations(self):
        """Вычислить все четыре бинарные операции и их вложение."""
        source = "x = 2.5 { result -> $[/ $[* $[- $[+ x 1] 1] 4] 2]. }"
        self.assertEqual(read_config(source), {"result": Decimal("5")})

    def test_fractional_division(self):
        """Сохранить десятичную запись результата деления."""
        expected = Decimal("0.3333333333333333333333333333")
        self.assertEqual(read_config("$[/ 1 3]"), {"value": expected})

    def test_unary_functions(self):
        """Вычислить abs и chr в префиксной записи."""
        source = """'( $[abs $[- 1 5]] $[chr 1040.0] $[chr 0] )"""
        expected = {"value": [Decimal("4"), "А", "\x00"]}
        self.assertEqual(read_config(source), expected)

    def test_constants(self):
        """Вычислить объявления по порядку и убрать их из результата."""
        source = 'value = 1.5 next = $[+ value 1] text = @"да"'
        source += " { value -> $[next]. label -> $[text]. }"
        self.assertEqual(
            read_config(source), {"value": Decimal("2.5"), "label": "да"}
        )

    def test_dictionary_constant_as_root(self):
        """Развернуть ссылку на словарь непосредственно в корень TOML."""
        source = "abs = { x -> 1.0. } $[abs]"
        self.assertEqual(read_config(source), {"x": Decimal("1.0")})

    def test_reject_incomplete_or_extra_input(self):
        """Отклонить пустой ввод, второй корень и пропущенные части."""
        for source in ("", "x = 1.0", "{} {}", "{ x -> .5 }", "'( .5"):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "строка .*столбец"):
                    convert(source)

    def test_syntax_error_position(self):
        """Указать строку и столбец недопустимого символа."""
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец 10"):
            convert("{\n  key -> !.\n}")

    def test_reject_invalid_values(self):
        """Отклонить целое вне выражения и формы вне грамматики."""
        sources = (
            "1", "'( 1 )", "x = 1 {}", "-1.0", "{ _a -> 1.0. }",
            '{ key -> "x". }', '@"unterminated', "$[abs(1)]",
            "$[+ 1]", "$[+ 1 2 3]", "$[chr 1 2]",
            "'(.1.2)", "$[+1 2]", "'( '{}'{} )",
        )
        for source in sources:
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    convert(source)

    def test_semantic_errors(self):
        """Отличить ошибки имён, типов и вычисления."""
        cases = {
            "$[+ missing 1]": "неизвестная константа missing",
            "x = $[+ later 1] later = 1.0 {}": "неизвестная константа later",
            "x = 1.0 x = 2.0 {}": "повторное объявление",
            "{ a -> 1.0. a -> 2.0. }": "повторный ключ",
            "x = @\"text\" $[+ x 1]": "числовые операнды",
            "$[/ 1 0]": "деление на ноль",
            "$[/ 0 0]": "деление на ноль",
            "$[chr 65.5]": "целый код",
            "$[chr 1114112]": "вне диапазона",
            "$[chr 55296]": "суррогатные",
            "$[len 1]": "неизвестная функция len",
        }
        for source, message in cases.items():
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, message):
                    convert(source)

    def test_constant_environment_is_per_document(self):
        """Не переносить имена между независимыми запусками."""
        convert("x = 1.0 {}")
        with self.assertRaisesRegex(ConfigError, "неизвестная константа"):
            convert("$[x]")

    def test_weather(self):
        """Проверить конфигурацию метеостанции."""
        expected = {"period_min": Decimal("16"), "offsets": [
            Decimal(".5"), Decimal("2.5"),
        ]}
        self.assertEqual(read_example("weather")["sampling"], expected)

    def test_library(self):
        """Проверить конфигурацию библиотеки."""
        data = read_example("library")
        self.assertEqual(data["shelf"], "А")
        self.assertEqual(data["genres"], ["История", "Наука"])
        self.assertEqual(data["branches"][-1]["loan_days"], Decimal("14"))

    def test_workshop(self):
        """Проверить конфигурацию производственного участка."""
        data = read_example("workshop")
        self.assertEqual(data["units_per_hour"], Decimal("8"))
        self.assertEqual(data["batches"], [[1, 2], [3, 4]])
        self.assertEqual(data["reserve"], {})
