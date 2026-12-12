"""Память данных, аккумулятор и цикл исполнения учебной ВМ."""

from .isa import ADDRESS_BITS, Instruction, Opcode
from .machine_code import INSTRUCTION_BYTES, decode


MIN_ADDRESS = 0
MAX_ADDRESS = (1 << ADDRESS_BITS) - 1
INITIAL_VALUE = 0


class VirtualMachine:
    """Хранить машинный код отдельно от изменяемых данных."""

    def __init__(self, code: bytes):
        self._code = code
        self._data: dict[int, int] = {}
        self.accumulator = INITIAL_VALUE

    def read_cell(self, address: int) -> int:
        """Прочитать ячейку, возвращая ноль для незаписанного адреса."""
        if not MIN_ADDRESS <= address <= MAX_ADDRESS:
            raise ValueError(f"адрес {address} выходит за границы памяти")
        return self._data.get(address, INITIAL_VALUE)

    def execute(self, instruction: Instruction) -> None:
        """Выполнить команду, полученную из машинного кода."""
        match instruction:
            case Instruction(Opcode.LOAD, int(value)):
                self.accumulator = value
            case Instruction(Opcode.READ, None):
                self.accumulator = self.read_cell(self.accumulator)
            case Instruction(Opcode.STORE, int(address)):
                self._data[address] = self.accumulator
            case Instruction(Opcode.GT, int(address)):
                self.accumulator = int(
                    self.accumulator > self.read_cell(address)
                )
            case _:
                raise ValueError("неподдерживаемая команда")

    def run(self) -> None:
        """Последовательно декодировать и выполнять команды до конца кода."""
        for offset in range(0, len(self._code), INSTRUCTION_BYTES):
            chunk = self._code[offset:offset + INSTRUCTION_BYTES]
            try:
                self.execute(decode(chunk))
            except ValueError as error:
                raise ValueError(f"смещение {offset}: {error}") from error

    def dump(self, start: int, end: int) -> dict[int, int]:
        """Снять дамп диапазона адресов, включая обе границы."""
        if not MIN_ADDRESS <= start <= end <= MAX_ADDRESS:
            raise ValueError(f"ожидается 0 <= START <= END <= {MAX_ADDRESS}")
        return {
            address: self._data.get(address, INITIAL_VALUE)
            for address in range(start, end + 1)
        }
