SET R0, 3
SET R1, 1
loop: OUT R0
SUB R0, R1
JZ R0, done
JMP loop
done: HALT
