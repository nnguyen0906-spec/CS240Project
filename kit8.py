"""Assemble and run Kit-8 source or little-endian machine code."""

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable, Iterator, Sequence


BYTE_MAX = 255
CODE_SIZE = 256
REGISTERS = {"R0": 0, "R1": 1, "R2": 2, "R3": 3}
LABEL = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
DECIMAL = re.compile(r"[0-9]+")

# Each operand describes its syntax, starting bit, and unshifted field mask.
REGISTER_A = ("register", 8, 0xF)
REGISTER_B = ("register", 4, 0xF)
BYTE = ("byte", 0, 0xFF)
TARGET = ("label", 0, 0xFF)

# The index in this table is the opcode in bits 15 through 12.
INSTRUCTIONS = (
    ("HALT", ()),
    ("SET", (REGISTER_A, BYTE)),
    ("ADD", (REGISTER_A, REGISTER_B)),
    ("SUB", (REGISTER_A, REGISTER_B)),
    ("AND", (REGISTER_A, REGISTER_B)),
    ("OR", (REGISTER_A, REGISTER_B)),
    ("LOAD", (REGISTER_A, BYTE)),
    ("STORE", (REGISTER_A, BYTE)),
    ("JMP", (TARGET,)),
    ("JZ", (REGISTER_A, TARGET)),
    ("IN", (REGISTER_A,)),
    ("OUT", (REGISTER_A,)),
)
OPCODES = {name: opcode for opcode, (name, _) in enumerate(INSTRUCTIONS)}


class KitError(Exception):
    """An invalid Kit-8 source program, code image, or execution."""


def decimal_byte(token: str, diagnostic: str) -> int:
    if not DECIMAL.fullmatch(token):
        raise KitError(diagnostic)
    # Trim leading zeroes before converting to keep even long inputs bounded.
    digits = token.lstrip("0") or "0"
    if len(digits) > 3:
        raise KitError(diagnostic)
    value = int(digits)
    if value > BYTE_MAX:
        raise KitError(diagnostic)
    return value


def assemble(source: str) -> list[int]:
    """Resolve labels and return a list of 16-bit words in code address order."""
    labels = {}
    instructions = []
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.split(";", 1)[0].strip()
        if not line:
            continue
        location = f"line {line_number}"
        if ":" in line:
            name, _, line = line.partition(":")
            name, line = name.strip(), line.strip()
            if not LABEL.fullmatch(name):
                raise KitError(f"{location}: invalid label")
            if name in labels:
                raise KitError(f"{location}: duplicate label {name}")
            if not line:
                raise KitError(f"{location}: expected instruction")
            labels[name] = len(instructions)
        if len(instructions) == CODE_SIZE:
            raise KitError(f"{location}: program exceeds 256 instructions")
        instructions.append((location, line))

    words = []
    for location, line in instructions:
        pieces = line.split(maxsplit=1)
        mnemonic = pieces[0]
        if mnemonic not in OPCODES:
            raise KitError(f"{location}: unknown instruction {mnemonic}")
        opcode = OPCODES[mnemonic]
        _, fields = INSTRUCTIONS[opcode]
        operands = [part.strip() for part in pieces[1].split(",")] if len(pieces) == 2 else []
        if len(operands) != len(fields) or any(len(token.split()) != 1 for token in operands):
            raise KitError(f"{location}: invalid operands")

        word = opcode << 12
        for token, (kind, shift, _) in zip(operands, fields):
            if kind == "register":
                if token not in REGISTERS:
                    raise KitError(f"{location}: invalid register {token}")
                value = REGISTERS[token]
            elif kind == "byte":
                value = decimal_byte(token, f"{location}: expected decimal byte (0..255)")
            else:
                if not LABEL.fullmatch(token):
                    raise KitError(f"{location}: invalid label")
                if token not in labels:
                    raise KitError(f"{location}: undefined label {token}")
                value = labels[token]
            word |= value << shift
        words.append(word)
    return words


def decode(word: int, pc: int) -> tuple[str, list[int]]:
    """Check the opcode, register numbers, and all fixed zero bits."""
    diagnostic = f"pc {pc}: invalid instruction word"
    if type(word) is not int or not 0 <= word <= 0xFFFF:
        raise KitError(diagnostic)
    opcode = word >> 12
    if opcode >= len(INSTRUCTIONS):
        raise KitError(diagnostic)

    mnemonic, fields = INSTRUCTIONS[opcode]
    remaining_bits = word & 0xFFF
    operands = []
    for kind, shift, mask in fields:
        value = (word >> shift) & mask
        if kind == "register" and value >= len(REGISTERS):
            raise KitError(diagnostic)
        remaining_bits &= ~(mask << shift)
        operands.append(value)
    if remaining_bits:
        raise KitError(diagnostic)
    return mnemonic, operands


def run(words: Sequence[int], inputs: Iterable[str] = ()) -> Iterator[int]:
    """Execute machine words and yield each OUT value as it occurs."""
    if len(words) > CODE_SIZE:
        raise KitError("pc 0: program exceeds 256 instructions")
    registers = [0] * len(REGISTERS)
    data = bytearray(BYTE_MAX + 1)
    pending_input = iter(inputs)
    pc = 0

    while True:
        if pc >= len(words):
            raise KitError(f"pc {pc}: no instruction at address")
        instruction = decode(words[pc], pc)
        next_pc = pc + 1
        match instruction:
            case "HALT", []:
                return
            case "SET", [register, value]:
                registers[register] = value
            case "ADD", [register, other]:
                registers[register] = (registers[register] + registers[other]) & BYTE_MAX
            case "SUB", [register, other]:
                registers[register] = (registers[register] - registers[other]) & BYTE_MAX
            case "AND", [register, other]:
                registers[register] &= registers[other]
            case "OR", [register, other]:
                registers[register] |= registers[other]
            case "LOAD", [register, address]:
                registers[register] = data[address]
            case "STORE", [register, address]:
                data[address] = registers[register]
            case "JMP", [target]:
                next_pc = target
            case "JZ", [register, target]:
                if registers[register] == 0:
                    next_pc = target
            case "IN", [register]:
                token = next(pending_input, None)
                if token is None:
                    raise KitError(f"pc {pc}: input missing")
                registers[register] = decimal_byte(token, f"pc {pc}: expected decimal input (0..255)")
            case "OUT", [register]:
                yield registers[register]
        pc = next_pc


def read_binary(path: Path) -> list[int]:
    contents = path.read_bytes()
    if len(contents) % 2:
        raise KitError("binary file must contain complete 16-bit words")
    return [
        int.from_bytes(contents[index:index + 2], "little")
        for index in range(0, len(contents), 2)
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--assemble", metavar="OUTPUT", type=Path, help="write little-endian bytes and exit")
    mode.add_argument("--binary", action="store_true", help="run a little-endian binary file")
    parser.add_argument("source", type=Path, help="source or binary file to read")
    parser.add_argument("inputs", nargs=argparse.REMAINDER, help="decimal input values consumed by IN")
    args = parser.parse_args(argv)
    if args.assemble is not None and args.inputs:
        parser.error("--assemble does not take program input values")

    try:
        if args.binary:
            words = read_binary(args.source)
        else:
            words = assemble(args.source.read_text(encoding="utf-8"))
        if args.assemble is not None:
            args.assemble.write_bytes(b"".join(word.to_bytes(2, "little") for word in words))
        else:
            for output in run(words, args.inputs):
                print(output, flush=True)
    except (KitError, OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
