"""Проверки эталона и входных данных ассемблера."""

import unittest
from pathlib import Path

from src.assembler import parse
from src.codec import encode

REFERENCE = Path(__file__).resolve().parents[1] / "examples/reference.json"
FIELDS = [(3, 688), (31, 3), (39, 580), (42, 511)]


class AssemblerTests(unittest.TestCase):
    def test_reference_fields(self):
        self.assertEqual(parse(REFERENCE.read_text()), FIELDS)

    def test_invalid_records(self):
        for source in (
            "{}", "[null]", '[{"op":"X","arg":1}]',
            '[{"op":"NEG","arg":4096}]', '[{"op":"LOAD","arg":true}]',
            '[{"op":"WRITE","arg":-1}]', '[{"op":"LOAD","arg":2147483648}]',
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse(source)

    def test_boundary_operands(self):
        source = '[{"op":"NEG","arg":4095},{"op":"READ","arg":2147483647}]'
        self.assertEqual(parse(source), [(42, 4095), (31, 2147483647)])

    def test_reference_bytes(self):
        expected = bytes.fromhex("03 AC 00 00 00 DF 00 00 00 00 "
                                 "27 91 00 00 00 EA 7F 00")
        self.assertEqual(encode(parse(REFERENCE.read_text())), expected)
