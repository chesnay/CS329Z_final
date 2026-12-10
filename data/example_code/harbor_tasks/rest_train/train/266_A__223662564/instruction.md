# 266/A: Stones on the Table

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 223662564 as WRONG_ANSWER. It passed 30 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

There are n stones on the table in a row, each of them can be red, green or blue. Count the minimum number of stones to take from the table so that any two neighboring stones had different colors. Stones in a row are considered neighboring if there are no other stones between them.

## Input

The first line contains integer n (1 ≤ n ≤ 50) — the number of stones on the table.

The next line contains string s, which represents the colors of the stones. We'll consider the stones in the row numbered from 1 to n from left to right. Then the i-th character s equals "R", if the i-th stone is red, "G", if it's green and "B", if it's blue.

## Output

Print a single integer — the answer to the problem.


## Samples

Sample 1 input:
3
RRG

Sample 1 output:
1

Sample 2 input:
5
RRRRR

Sample 2 output:
4

Sample 3 input:
4
BRBG

Sample 3 output:
0

## Teacher feedback

try again
