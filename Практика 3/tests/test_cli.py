"""Сквозные проверки интерфейса и ожидаемых дампов."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def cli(*args):
    """Запустить CLI как отдельный процесс."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src", *args], cwd=PROJECT,
        capture_output=True, encoding="utf-8", check=True,
    )


class CliTests(unittest.TestCase):
    def test_vectors(self):
        for name in ("positive", "mixed", "limits"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                binary = Path(d) / "program.bin"
                dump = Path(d) / "dump.csv"
                cli("assemble", f"examples/{name}.json", str(binary))
                cli("run", str(binary), str(dump), "256", "262")
                expected = PROJECT / f"examples/{name}.expected.csv"
                self.assertEqual(dump.read_text(), expected.read_text())

    def test_assembler_test_output(self):
        with tempfile.TemporaryDirectory() as d:
            binary = Path(d) / "reference.bin"
            result = cli("assemble", "examples/reference.json",
                         str(binary), "--test")
            self.assertEqual(result.stdout.splitlines(), [
                "Размер: 18 байт",
                "0x03, 0xAC, 0x00, 0x00, 0x00",
                "0xDF, 0x00, 0x00, 0x00, 0x00",
                "0x27, 0x91, 0x00, 0x00, 0x00",
                "0xEA, 0x7F, 0x00",
            ])
