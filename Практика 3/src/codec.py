"""Упаковка и чтение команд в формате варианта 20."""

from .assembler import ISA, Instruction

OPCODE_BITS = 6
OPCODE_MASK = (1 << OPCODE_BITS) - 1
FORMATS = {opcode: (bits, size) for opcode, bits, size in ISA.values()}


def encode(instructions):
    """Сформировать машинный код в порядке little-endian."""
    return b"".join(
        (opcode | (operand << OPCODE_BITS)).to_bytes(
            FORMATS[opcode][1], "little"
        )
        for opcode, operand in instructions
    )


BYTE_VALUES = 1 << 8


def decode(memory, pc, end):
    """Декодировать команду из общей памяти и вернуть следующий PC."""
    first_byte = memory.get(pc, 0)
    opcode = first_byte & OPCODE_MASK
    if opcode not in FORMATS:
        raise ValueError(f"адрес {pc}: неизвестный код A={opcode}")
    bits, size = FORMATS[opcode]
    next_pc = pc + size
    if next_pc > end:
        raise ValueError(f"адрес {pc}: неполная команда")
    cells = [memory.get(address, 0) for address in range(pc, next_pc)]
    if any(not 0 <= cell < BYTE_VALUES for cell in cells):
        raise ValueError(f"адрес {pc}: ячейка команды вне диапазона байта")
    word = int.from_bytes(bytes(cells), "little")
    if word >> (OPCODE_BITS + bits):
        raise ValueError(f"адрес {pc}: ненулевые резервные биты")
    return Instruction(opcode, word >> OPCODE_BITS), next_pc
