"""Интерпретатор с общей адресацией команд и данных."""

import csv

from .assembler import ISA
from .codec import decode

LOAD = ISA["LOAD"][0]
READ = ISA["READ"][0]
WRITE = ISA["WRITE"][0]
NEG = ISA["NEG"][0]
MAX_ADDRESS = (1 << ISA["READ"][1]) - 1


def execute(binary):
    """Выполнить программу и вернуть её память."""
    memory = dict(enumerate(binary))
    accumulator = 0
    pc = 0
    while pc < len(binary):
        instruction, pc = decode(memory, pc, len(binary))
        opcode, operand = instruction
        if opcode == LOAD:
            accumulator = operand
        elif opcode == READ:
            accumulator = memory.get(operand, 0)
        elif opcode == WRITE:
            memory[operand] = accumulator
        elif opcode == NEG:
            address = accumulator + operand
            if not 0 <= address <= MAX_ADDRESS:
                raise ValueError(f"NEG: адрес {address} вне памяти")
            accumulator = -memory.get(address, 0)
    return memory


def dump(memory, path, start, end):
    """Записать CSV с обеими границами диапазона включительно."""
    if not 0 <= start <= end <= MAX_ADDRESS:
        raise ValueError(f"ожидается 0 <= start <= end <= {MAX_ADDRESS}")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("address", "value"))
        writer.writerows((address, memory.get(address, 0))
                         for address in range(start, end + 1))
