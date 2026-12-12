"""Проверки кодирования по байтовым примерам методички."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.machine_code import encode


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class MachineCodeTest(unittest.TestCase):
    def test_specification_bytes(self):
        source = (EXAMPLES / "specification.yaml").read_text(
            encoding="utf-8"
        )
        expected = ["C9 BC 01 00", "60 00 00 00", "20 83 01 00", "39 E9 00 00"]
        self.assertEqual(
            [encode(command) for command in parse_program(source)],
            [bytes.fromhex(chunk) for chunk in expected],
        )

    def test_full_operand_widths(self):
        program = parse_program("- load: 8388607\n- store: 524287")
        self.assertEqual(
            b"".join(encode(command) for command in program),
            bytes.fromhex("C9 FF FF 3F A0 FF FF 03"),
        )
