import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from kit8 import KitError, assemble, decode, run


PROJECT = Path(__file__).resolve().parent


class Kit8TestCase(unittest.TestCase):
    def assertKitError(self, expected, operation, *args):
        with self.assertRaises(KitError) as raised:
            operation(*args)
        self.assertEqual(str(raised.exception), expected)


class AssemblerTests(Kit8TestCase):
    def test_all_twelve_encodings(self):
        source = """start: SET R3, 255
ADD R2, R1
SUB R0, R3
AND R3, R2
OR R1, R0
LOAD R2, 255
STORE R3, 255
JMP done
JZ R1, start
IN R0
OUT R3
done: HALT"""
        self.assertEqual(assemble(source), [
            0x13FF, 0x2210, 0x3030, 0x4320, 0x5100, 0x62FF,
            0x73FF, 0x800B, 0x9100, 0xA000, 0xB300, 0x0000,
        ])

    def test_comments_blank_lines_and_label_address(self):
        source = "\n ; ignored: label\nJMP _End9\n  \n_End9: HALT ; inline\n"
        self.assertEqual(assemble(source), [0x8001, 0])

    def test_maximum_program_and_last_address(self):
        source = "JMP last\n" + "HALT\n" * 254 + "last: HALT"
        words = assemble(source)
        self.assertEqual(len(words), 256)
        self.assertEqual(words[0], 0x80FF)
        self.assertEqual(list(run(words)), [])

    def test_unknown_instruction(self):
        self.assertKitError("line 1: unknown instruction COPY", assemble, "COPY R0, R1")

    def test_instruction_and_register_names_are_uppercase(self):
        self.assertKitError("line 1: unknown instruction halt", assemble, "halt")
        self.assertKitError("line 1: invalid register r0", assemble, "OUT r0")

    def test_missing_or_extra_commas(self):
        for source in ("ADD R0 R1", "ADD R0,,R1", "ADD R0,R1,"):
            with self.subTest(source=source):
                self.assertKitError("line 1: invalid operands", assemble, source)

    def test_invalid_register(self):
        self.assertKitError("line 1: invalid register R4", assemble, "OUT R4")

    def test_invalid_decimal_bytes(self):
        sources = ("SET R0, 256", "STORE R0, -1", "SET R0, +1", "SET R0, 0x01", "SET R0, ١")
        for source in sources:
            with self.subTest(source=source):
                self.assertKitError("line 1: expected decimal byte (0..255)", assemble, source)

    def test_undefined_label(self):
        self.assertKitError("line 1: undefined label nowhere", assemble, "JMP nowhere")

    def test_labels_are_case_sensitive(self):
        self.assertKitError("line 1: undefined label end", assemble, "JMP end\nEnd: HALT")
        self.assertEqual(assemble("JMP Done\ndone: HALT\nDone: HALT"), [0x8002, 0, 0])

    def test_duplicate_label(self):
        self.assertKitError("line 2: duplicate label x", assemble, "x: HALT\nx: HALT")

    def test_invalid_label(self):
        self.assertKitError("line 1: invalid label", assemble, "3x: HALT")

    def test_label_without_instruction(self):
        self.assertKitError("line 1: expected instruction", assemble, "x:")

    def test_program_too_long(self):
        self.assertKitError("line 257: program exceeds 256 instructions", assemble, "HALT\n" * 257)


class SimulatorTests(Kit8TestCase):
    def assertProgramOutput(self, expected, source, inputs=()):
        self.assertEqual(list(run(assemble(source), inputs)), expected)

    def assertExampleOutput(self, expected, name, inputs=()):
        source = (PROJECT / "examples" / f"{name}.asm").read_text(encoding="utf-8")
        self.assertProgramOutput(expected, source, inputs)

    def test_score_example(self):
        self.assertExampleOutput([12], "score")

    def test_countdown_example(self):
        self.assertExampleOutput([3, 2, 1], "countdown")

    def test_odd_parity_example(self):
        self.assertExampleOutput([1], "parity", ["13"])

    def test_even_parity_example(self):
        self.assertExampleOutput([0], "parity", ["8"])

    def test_add_wraps(self):
        self.assertProgramOutput([0], "SET R0, 255\nSET R1, 1\nADD R0, R1\nOUT R0\nHALT")

    def test_subtract_wraps(self):
        self.assertProgramOutput([255], "SET R1, 1\nSUB R0, R1\nOUT R0\nHALT")

    def test_or(self):
        self.assertProgramOutput([15, 6], "SET R0, 9\nSET R1, 6\nOR R0, R1\nOUT R0\nOUT R1\nHALT")

    def test_data_address_255_and_register_independence(self):
        self.assertProgramOutput([249, 249, 0], """SET R3, 249
STORE R3, 255
SET R3, 1
LOAD R2, 255
ADD R2, R3
LOAD R1, 255
SUB R2, R3
OUT R2
OUT R1
LOAD R1, 0
OUT R1
HALT""")

    def test_next_run_resets_all_machine_state(self):
        self.assertProgramOutput([], "SET R0, 42\nSTORE R0, 7\nHALT")
        self.assertProgramOutput([0, 0], "OUT R0\nLOAD R0, 7\nOUT R0\nHALT")

    def test_input_order_and_byte_boundaries(self):
        self.assertProgramOutput([0, 255], "IN R2\nIN R3\nOUT R2\nOUT R3\nHALT", ["000", "255"])

    def test_missing_input(self):
        self.assertKitError("pc 0: input missing", lambda: list(run([0xA000, 0])))

    def test_invalid_input(self):
        for token in ("256", "hello", "-1", "٠", ""):
            with self.subTest(token=token):
                self.assertKitError("pc 0: expected decimal input (0..255)",
                                    lambda: list(run([0xA000, 0], [token])))

    def test_fetch_past_program(self):
        self.assertKitError("pc 1: no instruction at address", lambda: list(run([0x1001])))

    def test_program_counter_does_not_wrap(self):
        self.assertKitError("pc 256: no instruction at address", lambda: list(run([0x1000] * 256)))

    def test_invalid_instruction_words(self):
        for word in (0xC000, 0xB400, 0x2011, 0x2040, 0x8100, 0xA010, 0x0001):
            with self.subTest(word=f"{word:04X}"):
                self.assertKitError("pc 0: invalid instruction word", lambda: list(run([word])))

    def test_halt_stops_before_next_word(self):
        self.assertEqual(list(run([0x0000, 0xC000])), [])

    def test_decoder_accepts_exactly_the_valid_words(self):
        valid = {0}
        for register in range(4):
            for byte in range(256):
                for opcode in (0x1000, 0x6000, 0x7000, 0x9000):
                    valid.add(opcode | (register << 8) | byte)
            for other in range(4):
                for opcode in (0x2000, 0x3000, 0x4000, 0x5000):
                    valid.add(opcode | (register << 8) | (other << 4))
            valid.add(0xA000 | (register << 8))
            valid.add(0xB000 | (register << 8))
        valid.update(range(0x8000, 0x8100))

        accepted = set()
        for word in range(65536):
            try:
                decode(word, 0)
            except KitError:
                continue
            accepted.add(word)
        self.assertEqual(accepted, valid)


class CommandLineTests(unittest.TestCase):
    def cli(self, *args, **options):
        return subprocess.run([sys.executable, str(PROJECT / "kit8.py"), *args],
                              cwd=PROJECT, text=True, stdout=subprocess.PIPE, **options)

    def test_source_to_little_endian_binary_to_output(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "countdown.bin"
            build = self.cli("--assemble", str(binary), "examples/countdown.asm", stderr=subprocess.PIPE)
            self.assertEqual((build.returncode, build.stdout, build.stderr), (0, "", ""))
            self.assertEqual(binary.read_bytes(), bytes.fromhex("03 10 01 11 00 B0 10 30 06 90 02 80 00 00"))

            result = self.cli("--binary", str(binary), stderr=subprocess.PIPE)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "3\n2\n1\n", ""))

    def test_output_remains_visible_before_runtime_error(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "partial.asm"
            source.write_text("SET R0, 42\nOUT R0\nIN R1\nHALT\n", encoding="utf-8")
            result = self.cli(str(source), stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "42\npc 2: input missing\n")

    def test_truncated_binary_reports_error(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "truncated.bin"
            binary.write_bytes(b"\x00")
            result = self.cli("--binary", str(binary), stderr=subprocess.PIPE)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "binary file must contain complete 16-bit words\n")


if __name__ == "__main__":
    unittest.main()
