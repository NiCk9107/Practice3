"""Кодирование и декодирование четырёхбайтовых команд."""

from .isa import OPERAND_BITS, Instruction, Opcode


INSTRUCTION_BYTES = 4
OPCODE_BITS = 7
OPCODE_MASK = (1 << OPCODE_BITS) - 1
BYTE_ORDER = "little"


def encode(instruction: Instruction) -> bytes:
    """Упаковать поля команды в четыре байта с младшим байтом первым."""
    word = instruction.opcode.value
    if instruction.operand is not None:
        word |= instruction.operand << OPCODE_BITS
    return word.to_bytes(INSTRUCTION_BYTES, BYTE_ORDER)


def decode(chunk: bytes) -> Instruction:
    """Извлечь код операции и, если нужно, поле B."""
    if len(chunk) != INSTRUCTION_BYTES:
        raise ValueError("команда должна занимать четыре байта")

    word = int.from_bytes(chunk, BYTE_ORDER)
    code = word & OPCODE_MASK
    try:
        opcode = Opcode(code)
    except ValueError as error:
        raise ValueError(f"неизвестный код операции {code}") from error

    operand_bits = OPERAND_BITS.get(opcode)
    if operand_bits is None:
        return Instruction(opcode)
    operand_mask = (1 << operand_bits) - 1
    operand = (word >> OPCODE_BITS) & operand_mask
    return Instruction(opcode, operand)
