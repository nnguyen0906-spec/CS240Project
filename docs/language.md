# Kit-8 language reference

Each instruction occupies one 16-bit word. The program counter begins at 0, advances one word at a time, and changes on a taken branch. R0–R3 and all 256 data cells are unsigned bytes and begin at 0. Code has its own address space of up to 256 words. Kit-8 has no status flags. Binary files store the low byte of each word first.

| Syntax | Word in hexadecimal nibbles | Effect |
|---|---|---|
| HALT | 0000 | Stop |
| SET R, n | 1rnn | Copy literal n into R |
| ADD R, S | 2rs0 | Write (R + S) modulo 256 into R |
| SUB R, S | 3rs0 | Write (R − S) modulo 256 into R |
| AND R, S | 4rs0 | Write the bitwise AND into R |
| OR R, S | 5rs0 | Write the bitwise OR into R |
| LOAD R, a | 6raa | Copy data[a] into R |
| STORE R, a | 7raa | Copy R into data[a] |
| JMP label | 80tt | Jump to the target instruction |
| JZ R, label | 9rtt | Jump if R is zero |
| IN R | Ar00 | Read the next decimal input into R |
| OUT R | Br00 | Print R as decimal followed by a newline |

Each character in the word column denotes four bits. r and s are register indices 0–3. nn, aa and tt are 8-bit literals, data addresses and absolute code addresses. Every literal zero is required. A label identifies the instruction on its line. Use uppercase instruction and register names, decimal literals from 0 to 255, commas between operands and a semicolon to start a comment. Labels are case-sensitive and may contain ASCII letters, digits or underscores, beginning with a letter or underscore.

Example: `ADD R2, R1` assembles to `0x2210`. The binary file contains `10 22` in hexadecimal. Invalid assembly reports a one-based line number. Invalid execution generally reports the zero-based program counter. A loop without a termination condition continues until interrupted.
