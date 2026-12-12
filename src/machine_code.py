"""Преобразование промежуточного представления в машинный код."""

from .isa import Instruction


INSTRUCTION_BYTES = 4
OPCODE_BITS = 7
BYTE_ORDER = "little"


def encode(instruction: Instruction) -> bytes:
    """Упаковать поля команды в четыре байта с младшим байтом первым."""
    word = instruction.opcode.value
    if instruction.operand is not None:
        word |= instruction.operand << OPCODE_BITS
    return word.to_bytes(INSTRUCTION_BYTES, BYTE_ORDER)
