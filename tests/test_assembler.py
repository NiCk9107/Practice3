"""Проверки промежуточного представления и ошибок входных данных."""

import unittest
from pathlib import Path

from src.assembler import parse_program


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class AssemblerTest(unittest.TestCase):
    def test_specification_fields(self):
        source = (EXAMPLES / "specification.yaml").read_text(
            encoding="utf-8"
        )
        expected = ["A=73, B=889", "A=96", "A=32, B=774", "A=57, B=466"]
        self.assertEqual(
            [command.fields() for command in parse_program(source)], expected
        )

    def test_operand_boundaries(self):
        program = parse_program("- load: 8388607\n- store: 524287\n- gt: 0")
        self.assertEqual([cmd.operand for cmd in program], [8388607, 524287, 0])

    def test_invalid_commands(self):
        cases = (
            "",
            "read",
            "- read: 1",
            "- load: true",
            "- load: -1",
            "- load: 8388608",
            "- store: 524288",
            "- gt: '34'",
            "- jump: 0",
            "- [",
        )
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    parse_program(source)
