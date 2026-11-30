"""Интерфейс командной строки для УВМ."""

import argparse
from pathlib import Path

from .assembler import parse
from .codec import FORMATS, encode
from .vm import dump, execute


def assembler_parser(commands):
    """Задать аргументы ассемблера."""
    parser = commands.add_parser("assemble", help="ассемблировать JSON")
    parser.add_argument("source", type=Path, help="исходный JSON")
    parser.add_argument("output", type=Path, help="выходной бинарный файл")
    parser.add_argument("--test", action="store_true", help="режим теста")
    parser.set_defaults(action=assemble)


def assemble(args):
    """Записать машинный код и вывести размер файла."""
    instructions = parse(args.source.read_text(encoding="utf-8-sig"))
    binary = encode(instructions)
    args.output.write_bytes(binary)
    print(f"Размер: {len(binary)} байт")
    if args.test:
        offset = 0
        for opcode, _ in instructions:
            end = offset + FORMATS[opcode][1]
            print(", ".join(f"0x{byte:02X}" for byte in binary[offset:end]))
            offset = end


def interpreter_parser(commands):
    """Задать аргументы интерпретатора."""
    parser = commands.add_parser("run", help="выполнить бинарную программу")
    parser.add_argument("binary", type=Path)
    parser.add_argument("dump", type=Path)
    parser.add_argument("start", type=int, help="первый адрес дампа")
    parser.add_argument("end", type=int, help="последний адрес дампа")
    parser.set_defaults(action=run)


def run(args):
    """Выполнить программу и сохранить указанный диапазон памяти."""
    memory = execute(args.binary.read_bytes())
    dump(memory, args.dump, args.start, args.end)


def main():
    """Выполнить команду и вернуть код завершения."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 20")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler_parser(commands)
    interpreter_parser(commands)
    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
