"""Разбор программы JSON и представление команд УВМ."""

import json
from typing import NamedTuple


class Instruction(NamedTuple):
    """Поля A и B машинной команды."""

    opcode: int
    operand: int


ISA = {
    "LOAD": (3, 31, 5),
    "READ": (31, 31, 5),
    "WRITE": (39, 31, 5),
    "NEG": (42, 12, 3),
}


def parse(source):
    """Проверить структуру JSON и вернуть последовательность команд."""
    records = json.loads(source)
    if not isinstance(records, list):
        raise ValueError("программа должна быть массивом JSON")
    return [parse_record(record, index)
            for index, record in enumerate(records, start=1)]


def parse_record(record, index):
    """Преобразовать одну команду, проверяя мнемонику и поле B."""
    label = f"команда {index}"
    if not isinstance(record, dict) or record.keys() != {"op", "arg"}:
        raise ValueError(f"{label}: ожидаются поля op и arg")
    name, operand = record["op"], record["arg"]
    if not isinstance(name, str) or name not in ISA:
        raise ValueError(f"{label}: неизвестная операция {name!r}")
    opcode, bits, _ = ISA[name]
    if type(operand) is not int or not 0 <= operand < (1 << bits):
        raise ValueError(f"{label}: arg должен быть в 0..{(1 << bits)-1}")
    return Instruction(opcode, operand)
