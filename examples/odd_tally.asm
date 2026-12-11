; Input: count followed by that many bytes. Output: odd count, then odd sum mod 256.
; Data cell 0 holds the count of odd values. Cell 1 holds their sum.
        IN R0
        SET R3, 1
scan:   JZ R0, done
        IN R1
        SET R2, 1
        AND R2, R1      ; R2 = 0 for even input, 1 for odd input.
        JZ R2, next
        LOAD R2, 0
        ADD R2, R3
        STORE R2, 0
        LOAD R2, 1
        ADD R2, R1
        STORE R2, 1
next:   SUB R0, R3      ; Every value consumed reduces the count.
        JMP scan
done:   LOAD R2, 0
        OUT R2
        LOAD R2, 1
        OUT R2
        HALT
