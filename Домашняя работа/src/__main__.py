"""Командный интерфейс конвертера."""

import argparse
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from .converter import ConfigError, convert


def write_output(path, result):
    """Записать полный результат и заменить целевой файл."""
    stream = NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(result.encode("utf-8"))
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    """Прочитать UTF-8 из stdin и записать результат в указанный файл."""
    parser = argparse.ArgumentParser(
        description="Преобразование учебной конфигурации в TOML",
    )
    parser.add_argument(
        "--output", required=True, type=Path,
        help="путь к выходному TOML-файлу (UTF-8)",
    )
    args = parser.parse_args()
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        result = convert(source)
        write_output(args.output, result)
    except (ConfigError, UnicodeError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
