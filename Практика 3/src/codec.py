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
