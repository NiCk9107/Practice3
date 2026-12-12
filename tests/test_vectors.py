"""Проверка трёх векторов через оба приложения командной строки."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
VECTOR_START = 100
VECTOR_END = 105
SCALAR_ADDRESS = 106


def invoke(*args: str | Path) -> None:
    """Запустить CLI проекта и передать его ошибки тесту."""
    subprocess.run(
        [sys.executable, "-m", "src", *args],
        cwd=PROJECT,
        check=True,
        stdout=subprocess.DEVNULL,
    )


class VectorTest(unittest.TestCase):
    def test_compare_three_vectors_in_place(self):
        cases = {
            "vector_mixed": [0, 0, 1, 1, 0, 0],
            "vector_all_false": [0, 0, 0, 0, 0, 0],
            "vector_all_true": [1, 1, 1, 1, 1, 1],
        }
        with tempfile.TemporaryDirectory() as output:
            binary = Path(output) / "program.bin"
            dump = Path(output) / "dump.json"
            for name, result in cases.items():
                with self.subTest(program=name):
                    source = PROJECT / "examples" / f"{name}.yaml"
                    invoke("assemble", source, binary)
                    invoke(
                        "interpret", binary, dump,
                        str(VECTOR_START), str(SCALAR_ADDRESS),
                    )
                    expected = {
                        str(address): value
                        for address, value in zip(
                            range(VECTOR_START, VECTOR_END + 1), result
                        )
                    }
                    expected[str(SCALAR_ADDRESS)] = 34
                    data = json.loads(dump.read_text(encoding="utf-8"))
                    self.assertEqual(data, expected)
