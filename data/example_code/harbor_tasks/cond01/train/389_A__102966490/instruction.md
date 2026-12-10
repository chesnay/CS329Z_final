# 389/A: Fox and Number Game

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 102966490 as WRONG_ANSWER. It passed 33 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Fox Ciel is playing a game with numbers now.

Ciel has n positive integers: x1, x2, ..., xn. She can do the following operation as many times as needed: select two different indexes i and j such that xi > xj hold, and then apply assignment xi = xi - xj. The goal is to make the sum of all numbers as small as possible.

Please help Ciel to find this minimal sum.

## Input

The first line contains an integer n (2 ≤ n ≤ 100). Then the second line contains n integers: x1, x2, ..., xn (1 ≤ xi ≤ 100).

## Output

Output a single integer — the required minimal sum.


## Note

In the first example the optimal way is to do the assignment: x2 = x2 - x1.

In the second example the optimal sequence of operations is: x3 = x3 - x2, x2 = x2 - x1.

## Samples

Sample 1 input:
2
1 2

Sample 1 output:
2

Sample 2 input:
3
2 4 6

Sample 2 output:
6

Sample 3 input:
2
12 18

Sample 3 output:
12

Sample 4 input:
5
45 12 27 30 18

Sample 4 output:
15

## Teacher feedback

try again
