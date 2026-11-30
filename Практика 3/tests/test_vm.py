"""Проверки интерпретатора и единой памяти."""

import unittest
from pathlib import Path

from src.assembler import parse
from src.codec import encode
from src.vm import execute

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def run_example(name):
    """Собрать и выполнить пример из папки examples."""
    source = (EXAMPLES / f"{name}.json").read_text(encoding="utf-8")
    return execute(encode(parse(source)))


class VmTests(unittest.TestCase):
    def test_copy(self):
        memory = run_example("copy")
        self.assertEqual([memory[i] for i in range(256, 259)], [8, 0, 27])
        self.assertEqual([memory[i] for i in range(320, 323)], [8, 0, 27])

    def test_code_and_data_share_memory(self):
        memory = execute(encode([(3, 67), (39, 10), (3, 0), (39, 256)]))
        self.assertEqual(memory[256], 1)
        self.assertEqual(memory[0], 195)

    def test_bad_machine_code(self):
        for binary in (b"\x00", b"\x03", bytes.fromhex("03 00 00 00 80")):
            with self.subTest(binary=binary), self.assertRaises(ValueError):
                execute(binary)

    def test_neg_uses_accumulator_plus_offset(self):
        memory = run_example("neg")
        self.assertEqual((memory[259], memory[260]), (19, -19))

    def test_neg_rejects_out_of_range_address(self):
        binary = encode([(3, 2147483647), (42, 1)])
        with self.assertRaisesRegex(ValueError, "вне памяти"):
            execute(binary)
