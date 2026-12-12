"""Проверки операций с памятью и диагностики машинного кода."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.interpreter import MAX_ADDRESS, VirtualMachine
from src.machine_code import encode


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def run_source(source: str) -> VirtualMachine:
    """Собрать и выполнить тестовую YAML-программу."""
    code = b"".join(encode(cmd) for cmd in parse_program(source))
    vm = VirtualMachine(code)
    vm.run()
    return vm


class InterpreterTest(unittest.TestCase):
    def test_copy_array(self):
        source = (EXAMPLES / "copy_array.yaml").read_text(encoding="utf-8")
        vm = run_source(source)
        self.assertEqual(vm.dump(10, 12), {10: 17, 11: 42, 12: 99})
        self.assertEqual(vm.dump(20, 22), {20: 17, 21: 42, 22: 99})

    def test_read_uninitialized_cell_at_max_address(self):
        vm = run_source(f"- load: {MAX_ADDRESS}\n- read\n- store: 0")
        self.assertEqual(vm.dump(0, 0), {0: 0})
        self.assertEqual(vm.dump(MAX_ADDRESS, MAX_ADDRESS), {MAX_ADDRESS: 0})

    def test_read_outside_memory(self):
        with self.assertRaisesRegex(ValueError, "выходит за границы памяти"):
            run_source(f"- load: {MAX_ADDRESS + 1}\n- read")

    def test_invalid_dump_ranges(self):
        vm = VirtualMachine(b"")
        for start, end in ((1, 0), (-1, 0), (0, MAX_ADDRESS + 1)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    vm.dump(start, end)

    def test_truncated_instruction(self):
        with self.assertRaisesRegex(ValueError, "смещение 4"):
            VirtualMachine(bytes.fromhex("60 00 00 00 C9")).run()

    def test_unknown_opcode(self):
        with self.assertRaisesRegex(ValueError, "неизвестный код операции"):
            VirtualMachine(bytes.fromhex("7F 00 00 00")).run()

    def test_strict_greater_than(self):
        source = (EXAMPLES / "compare.yaml").read_text(encoding="utf-8")
        vm = run_source(source)
        self.assertEqual(vm.dump(30, 33), {30: 34, 31: 1, 32: 0, 33: 0})
