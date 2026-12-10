# 611/B: New Year and Old Property

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 15119422 as RUNTIME_ERROR. It passed 7 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

The year 2015 is almost over.

Limak is a little polar bear. He has recently learnt about the binary system. He noticed that the passing year has exactly one zero in its representation in the binary system — 201510 = 111110111112. Note that he doesn't care about the number of zeros in the decimal representation.

Limak chose some interval of years. He is going to count all years from this interval that have exactly one zero in the binary representation. Can you do it faster?

Assume that all positive integers are always written without leading zeros.

## Input

The only line of the input contains two integers a and b (1 ≤ a ≤ b ≤ 10^{18}) — the first year and the last year in Limak's interval respectively.

## Output

Print one integer – the number of years Limak will count in his chosen interval.


## Note

In the first sample Limak's interval contains numbers 510 = 1012, 610 = 1102, 710 = 1112, 810 = 10002, 910 = 10012 and 1010 = 10102. Two of them (1012 and 1102) have the described property.

## Samples

Sample 1 input:
5 10

Sample 1 output:
2

Sample 2 input:
2015 2015

Sample 2 output:
1

Sample 3 input:
100 105

Sample 3 output:
0

Sample 4 input:
72057594000000000 72057595000000000

Sample 4 output:
26

## Teacher feedback

try again
