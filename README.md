# Kit-8 | CS 240 Module 2 | Nhan Nguyen and Malachi Winder

Kit-8 is a byte-oriented assembly language with four registers, 256 data cells, and up to 256 instructions in a separate code area. This implementation assembles all 12 instructions from the Module 1 specification and executes their actual 16-bit encodings.

## Build and run

Extract the ZIP and open a terminal in the `Kit-8-Module-2` folder. Use Python 3.10 or newer. The project uses the Python standard library and runs directly from source. No separate build or package installation is required. If your terminal uses `python3` or `py`, substitute that command for `python`.

```text
python --version
python kit8.py examples/score.asm
python kit8.py examples/countdown.asm
python kit8.py examples/parity.asm 13
python kit8.py examples/parity.asm 8
```

Each `IN` consumes the next command-line value after the file name. Supply unsigned decimal values from `0` through `255`. Each `OUT` prints one unsigned decimal value on its own line. Diagnostics go to standard error with exit status `1` for assembly or execution errors. Any output printed before an execution error stays visible.

To assemble a binary file and execute it separately, put the option before the input file path. Binary files contain consecutive 16-bit words in little-endian order.

```text
python kit8.py --assemble countdown.bin examples/countdown.asm
python kit8.py --binary countdown.bin
```

## Tests and included files

```text
python -m unittest -v test_kit8
```

| File | Contents |
|---|---|
| `kit8.py` | Two-pass assembler, instruction decoder, simulator, and command-line entry point |
| `examples/*.asm` | The three programs from Module 1 |
| `test_kit8.py` | 34 automated tests covering source syntax, encodings, execution, errors, and the command line |
| `RESULTS.txt` | Captured outputs from the examples and the test suite |
| `DEMO.md` | Short source-to-binary demonstration and a diagnostic example |
| `PROGRESS_REPORT.md` | Completed work, approval status, and implementation decisions |

## AI Acknowledgement

AI was used to help draft, scaffold, and brainstorm ideas for this project.