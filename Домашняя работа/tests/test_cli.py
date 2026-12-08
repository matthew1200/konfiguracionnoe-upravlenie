"""Интеграционные проверки отдельного процесса CLI."""

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI_ERROR = 1
ARGUMENT_ERROR = 2


def run_cli(source, *arguments):
    """Запустить CLI с байтовым stdin и захватить оба потока."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src", *arguments],
        input=source, cwd=ROOT, capture_output=True, check=False,
        timeout=10,
    )


class CliTests(unittest.TestCase):
    """Проверки файлов и кодов завершения."""

    def test_output_path_and_utf8(self):
        """Записать TOML в путь с пробелами и кириллицей."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "мой файл.toml"
            source = '\ufeff{ title -> @"Вход". }'.encode("utf-8")
            result = run_cli(source, "--output", str(output))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, b"")
            data = tomllib.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(data, {"title": "Вход"})

    def test_parse_error_preserves_output(self):
        """Оставить прежний файл при ошибке преобразования."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "out.toml"
            output.write_bytes(b"old")
            result = run_cli(b"{ x -> 1 }", "--output", str(output))
            self.assertEqual(result.returncode, CLI_ERROR)
            self.assertIn("строка 1".encode(), result.stderr)
            self.assertEqual(output.read_bytes(), b"old")

    def test_output_io_error(self):
        """Вернуть ошибку при записи в отсутствующий каталог."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "missing" / "out.toml"
            result = run_cli(b"{}", "--output", str(output))
            self.assertEqual(result.returncode, CLI_ERROR)
            self.assertTrue(result.stderr)
            self.assertFalse(output.exists())

    def test_missing_output_option(self):
        """Требовать ключ --output."""
        result = run_cli(b"{}")
        self.assertEqual(result.returncode, ARGUMENT_ERROR)
        self.assertIn(b"--output", result.stderr)

    def test_invalid_utf8(self):
        """Отклонить ввод с неверной кодировкой."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "out.toml"
            result = run_cli(b"\xff", "--output", str(output))
            self.assertEqual(result.returncode, CLI_ERROR)
            self.assertFalse(output.exists())
