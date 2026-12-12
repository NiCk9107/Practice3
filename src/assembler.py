"""Разбор программы на YAML и построение списка команд."""

import yaml

from .isa import MIN_OPERAND, OPERAND_BITS, Instruction, Opcode


OPCODES = {opcode.name.lower(): opcode for opcode in Opcode}


def parse_instruction(entry: object) -> Instruction:
    """Разобрать один элемент списка и проверить диапазон операнда."""
    if entry == "read":
        return Instruction(Opcode.READ)
    if not isinstance(entry, dict) or len(entry) != 1:
        raise ValueError("ожидается read или запись вида 'команда: число'")

    name, operand = next(iter(entry.items()))
    if name not in OPCODES:
        raise ValueError(f"неизвестная команда {name!r}")

    opcode = OPCODES[name]
    if opcode == Opcode.READ:
        raise ValueError("команда read записывается без операнда")
    limit = 1 << OPERAND_BITS[opcode]
    if type(operand) is not int or not MIN_OPERAND <= operand < limit:
        raise ValueError(f"{name}: ожидается целое число от 0 до {limit - 1}")
    return Instruction(opcode, operand)


def parse_program(source: str) -> list[Instruction]:
    """Преобразовать текст YAML в промежуточное представление."""
    try:
        entries = yaml.safe_load(source)
    except yaml.YAMLError as error:
        raise ValueError(f"неверный YAML: {error}") from error

    if not isinstance(entries, list):
        raise ValueError("программа должна быть списком команд YAML")

    instructions = []
    for index, entry in enumerate(entries, start=1):
        try:
            instructions.append(parse_instruction(entry))
        except ValueError as error:
            raise ValueError(f"команда {index}: {error}") from error
    return instructions
