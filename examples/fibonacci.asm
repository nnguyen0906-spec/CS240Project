; Input: number of terms. Output: Fibonacci numbers reduced modulo 256.
; R0 = terms left, R1 = current, R2 = following, R3 = scratch.
        IN R0
        SET R1, 0
        SET R2, 1
loop:   JZ R0, done
        OUT R1
        STORE R2, 0     ; Save the old following term before adding.
        ADD R2, R1      ; New following = old following + old current.
        LOAD R1, 0      ; New current = old following.
        SET R3, 1
        SUB R0, R3
        JMP loop
done:   HALT
