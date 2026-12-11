"""End-to-end checks for the final two Kit-8 demonstration programs."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "kit8.py"), *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True, timeout=5)


class DemoTests(unittest.TestCase):
    def check_output(self, program, inputs, output):
        result = cli(f"examples/{program}.asm", *inputs)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, "".join(f"{value}\n" for value in output), ""))

    def test_fibonacci_eight_terms(self):
        self.check_output("fibonacci", [8], [0, 1, 1, 2, 3, 5, 8, 13])

    def test_fibonacci_empty(self):
        self.check_output("fibonacci", [0], [])

    def test_fibonacci_one_term(self):
        self.check_output("fibonacci", [1], [0])

    def test_fibonacci_byte_wrap(self):
        self.check_output("fibonacci", [15], [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 121])

    def test_tally_mixed(self):
        self.check_output("odd_tally", [6, 4, 7, 3, 8, 5, 2], [3, 15])

    def test_tally_no_samples(self):
        self.check_output("odd_tally", [0], [0, 0])

    def test_tally_sum_wrap_and_even_values(self):
        self.check_output("odd_tally", [4, 255, 2, 3, 0], [2, 2])

    def test_tally_missing_sample(self):
        result = cli("examples/odd_tally.asm", 2, 7)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (1, "", "pc 3: input missing\n"))

    def test_tally_from_saved_binary(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "tally.bin"
            build = cli("--assemble", binary, "examples/odd_tally.asm")
            self.assertEqual((build.returncode, build.stdout, build.stderr), (0, "", ""))
            result = cli("--binary", binary, 6, 4, 7, 3, 8, 5, 2)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "3\n15\n", ""))


if __name__ == "__main__":
    unittest.main()
