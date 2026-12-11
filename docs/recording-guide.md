# Kit-8 recording guide

Aim for 3 minutes 40 seconds. Record the editor and terminal side by side with a readable font. Start in the folder containing kit8.py. Before recording, open examples/fibonacci.asm and examples/odd_tally.asm in separate tabs. Use Python 3.10 or newer; on Windows, replace python with py if needed.

| Time | What to show | What to say or do |
|---|---|---|
| 0:00–0:25 | Opening slide or repository README | Introduce Nhan and Malachi. “Kit-8 is the assembly language we designed for CS 240. Today we’ll run two programs on its four-register, 8-bit machine.” |
| 0:25–1:25 | Fibonacci source, then terminal | Show the loop and point to STORE, ADD and LOAD. Explain that saving the old next term lets the program advance both values correctly. Say the input is eight terms and predict the sequence before you press Enter. Show every line of the output. |
| 1:25–2:35 | Odd-tally source, then terminal | The first 6 is the number of samples. Point to AND and JZ. Show which samples are odd: 7, 3 and 5. Predict a count of 3 and a sum of 15. Run the command and identify the two output lines. |
| 2:35–3:10 | Terminal, same six samples | Assemble the tally into tally.bin, then run the saved binary. The assemble command exits quietly. Point out that executing the binary produces 3 and 15 again. |
| 3:10–3:40 | Test summary and limits | Run the suite. Show “Ran 43 tests” and “OK.” Explain that byte arithmetic wraps after 255, then end the recording. |

### Commands in recording order

```sh
python kit8.py examples/fibonacci.asm 8
python kit8.py examples/odd_tally.asm 6 4 7 3 8 5 2
python kit8.py --assemble tally.bin examples/odd_tally.asm
python kit8.py --binary tally.bin 6 4 7 3 8 5 2
python -m unittest discover -q
```

Fibonacci prints eight lines: 0, 1, 1, 2, 3, 5, 8, 13. Odd tally prints two: 3 and 15. These are the actual outputs in [the captured transcript](demo-results.txt). To split the narration, Nhan can introduce the project and show Fibonacci, and Malachi can show the tally, binary run and tests. Either person can run all commands if recording alone.
