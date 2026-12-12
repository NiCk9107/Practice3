"""Команды запуска ассемблера и интерпретатора УВМ."""

import argparse
import json
from pathlib import Path

from .assembler import parse_program
from .interpreter import VirtualMachine
from .machine_code import encode


def assemble(args: argparse.Namespace) -> None:
    """Собрать YAML-программу и записать машинный код."""
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    encoded = [encode(instruction) for instruction in program]
    args.binary.write_bytes(b"".join(encoded))
    print(f"Ассемблировано команд: {len(program)}")
    if args.fields:
        for instruction in program:
            print(instruction.fields())
    if args.test:
        for chunk in encoded:
            print(", ".join(f"0x{value:02X}" for value in chunk))


def interpret(args: argparse.Namespace) -> None:
    """Выполнить двоичную программу и записать дамп в JSON."""
    vm = VirtualMachine(args.binary.read_bytes())
    vm.run()
    dump = json.dumps(vm.dump(args.start, args.end), indent=2)
    args.dump.write_text(dump + "\n", encoding="utf-8")
    print(f"Дамп памяти сохранён: {args.dump}")


def main() -> None:
    """Прочитать аргументы CLI и запустить выбранную операцию."""
    parser = argparse.ArgumentParser(description="Учебная ВМ, вариант 4")
    commands = parser.add_subparsers(dest="command", required=True)

    assembly = commands.add_parser("assemble", help="ассемблировать YAML")
    assembly.add_argument("source", type=Path, help="исходный файл YAML")
    assembly.add_argument("binary", type=Path, help="выходной файл")
    modes = assembly.add_mutually_exclusive_group()
    modes.add_argument("--test", action="store_true", help="показать байты")
    modes.add_argument("--fields", action="store_true", help="показать поля")
    assembly.set_defaults(action=assemble)


    execution = commands.add_parser("interpret", help="выполнить машинный код")
    execution.add_argument("binary", type=Path, help="двоичная программа")
    execution.add_argument("dump", type=Path, help="выходной JSON-файл")
    execution.add_argument("start", type=int, help="первый адрес дампа")
    execution.add_argument("end", type=int, help="последний адрес дампа")
    execution.set_defaults(action=interpret)

    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
