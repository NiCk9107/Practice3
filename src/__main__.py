"""Команды запуска ассемблера УВМ."""

import argparse
from pathlib import Path

from .assembler import parse_program


def assemble(args: argparse.Namespace) -> None:
    """Прочитать исходный файл и вывести разобранные команды."""
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    if args.test:
        for instruction in program:
            print(instruction.fields())


def main() -> None:
    """Прочитать аргументы CLI и запустить выбранную операцию."""
    parser = argparse.ArgumentParser(description="Учебная ВМ, вариант 4")
    commands = parser.add_subparsers(dest="command", required=True)

    assembly = commands.add_parser("assemble", help="ассемблировать YAML")
    assembly.add_argument("source", type=Path, help="исходный файл YAML")
    assembly.add_argument("binary", type=Path, help="выходной файл")
    assembly.add_argument("--test", action="store_true", help="показать поля")
    assembly.set_defaults(action=assemble)

    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
