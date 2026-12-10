# 32/C: Flea

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 133978364 as WRONG_ANSWER. It passed 16 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

It is known that fleas in Berland can jump only vertically and horizontally, and the length of the jump is always equal to s centimeters. A flea has found herself at the center of some cell of the checked board of the size n × m centimeters (each cell is 1 × 1 centimeters). She can jump as she wishes for an arbitrary number of times, she can even visit a cell more than once. The only restriction is that she cannot jump out of the board.

The flea can count the amount of cells that she can reach from the starting position (x, y). Let's denote this amount by dx, y. Your task is to find the number of such starting positions (x, y), which have the maximum possible value of dx, y.

## Input

The first line contains three integers n, m, s (1 ≤ n, m, s ≤ 10^{6}) — length of the board, width of the board and length of the flea's jump.

## Output

Output the only integer — the number of the required starting positions of the flea.


## Samples

Sample 1 input:
2 3 1000000

Sample 1 output:
6

Sample 2 input:
3 3 2

Sample 2 output:
4

## Teacher feedback

try again
