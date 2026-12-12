"""Коды операций и промежуточное представление команд."""

from dataclasses import dataclass
from enum import IntEnum


MIN_OPERAND = 0
ADDRESS_BITS = 19
CONSTANT_BITS = 23


class Opcode(IntEnum):
    """Значения поля A из спецификации УВМ."""

    LOAD = 73
    READ = 96
    STORE = 32
    GT = 57


OPERAND_BITS = {
    Opcode.LOAD: CONSTANT_BITS,
    Opcode.STORE: ADDRESS_BITS,
    Opcode.GT: ADDRESS_BITS,
}


@dataclass(frozen=True)
class Instruction:
    """Команда с кодом операции A и необязательным полем B."""

    opcode: Opcode
    operand: int | None = None

    def fields(self) -> str:
        """Вернуть поля в формате, используемом в спецификации."""
        opcode = f"A={self.opcode.value}"
        if self.operand is None:
            return opcode
        return f"{opcode}, B={self.operand}"
