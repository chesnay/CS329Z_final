# 747/A: Display Size

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 104177111 as WRONG_ANSWER. It passed 27 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

A big company decided to launch a new series of rectangular displays, and decided that the display must have exactly n pixels.

Your task is to determine the size of the rectangular display — the number of lines (rows) of pixels a and the number of columns of pixels b, so that:

- there are exactly n pixels on the display;
- the number of rows does not exceed the number of columns, it means a ≤ b;
- the difference b - a is as small as possible.

## Input

The first line contains the positive integer n (1 ≤ n ≤ 10^{6}) — the number of pixels display should have.

## Output

Print two integers — the number of rows and columns on the display.


## Note

In the first example the minimum possible difference equals 2, so on the display should be 2 rows of 4 pixels.

In the second example the minimum possible difference equals 0, so on the display should be 8 rows of 8 pixels.

In the third example the minimum possible difference equals 4, so on the display should be 1 row of 5 pixels.

## Samples

Sample 1 input:
8

Sample 1 output:
2 4

Sample 2 input:
64

Sample 2 output:
8 8

Sample 3 input:
5

Sample 3 output:
1 5

Sample 4 input:
999999

Sample 4 output:
999 1001

## Teacher feedback

try again
