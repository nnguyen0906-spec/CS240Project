# Kit-8 assembly language

CS 240 final project, Route 1. Nhan Nguyen and Malachi Winder.

Kit-8 turns a small assembly program into 16-bit machine instructions and runs them on a simulated 8-bit computer. The assembler, binary loader and simulator share the same instruction definitions. The two final demos are Fibonacci and an odd-value tally.

## Clone and run

```sh
git clone https://github.com/nnguyen0906-spec/CS240Project.git
cd CS240Project
```

Use Python 3.10 or newer. The project uses only the Python standard library. On Windows, use `py` if that is how Python is installed. On macOS or Linux, `python3` also works.

```sh
python --version
python kit8.py examples/fibonacci.asm 8
python kit8.py examples/odd_tally.asm 6 4 7 3 8 5 2
python -m unittest discover -v
```

| Program | Input | Expected output | Observed output |
|---|---|---|---|
| Fibonacci | 8 terms | 0, 1, 1, 2, 3, 5, 8, 13 | 0, 1, 1, 2, 3, 5, 8, 13 |
| Odd tally | 6 samples followed by 4, 7, 3, 8, 5, 2 | 3 odd values, sum 15 | 3, then 15 |

Each output number appears on its own line. Fibonacci holds two successive terms in registers and saves a value to memory before updating the pair. Odd tally branches on each sample's low bit and keeps separate count and sum cells. Both use byte arithmetic, so 255 + 1 gives 0.

## Save and run machine code

```sh
python kit8.py --assemble tally.bin examples/odd_tally.asm
python kit8.py --binary tally.bin 6 4 7 3 8 5 2
```

The first command writes 40 bytes and exits quietly. The second reads that file and prints 3 and 15. Input comes from decimal command-line arguments. Diagnostics go to standard error and produce exit status 1 for invalid assembly or execution.

## Test results and deliverables

All 43 tests passed. The suite includes 14 assembler tests, 17 simulator and decoder tests, 3 original command-line tests and 9 final-demo tests. One decoder test checks all 65,536 possible instruction words.

- [Full test output](docs/test-results.txt) and [demo transcripts](docs/demo-results.txt)
- [Language and encoding reference](docs/language.md)
- [Recording guide with timings and commands](docs/recording-guide.md)
- [Five-slide presentation](docs/Kit8_Presentation.pptx)
- [Five-page report](docs/Kit8_Report.pdf)
- [Reference implementation](kit8.py), [Module 2 tests](test_kit8.py) and [final demo tests](test_demos.py)

## Sources and collaboration

The language follows the team's CS 240 Module 1 specification. Its implementation and original 34 tests come from the team's Module 2 submission. OpenAI ChatGPT/Codex assisted with the earlier design and scaffolding, developed the final example programs and additional tests, and helped prepare the documentation, slides and report.
