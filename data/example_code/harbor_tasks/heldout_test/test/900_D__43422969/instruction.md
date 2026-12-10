# 900/D: Unusual Sequences

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 43422969 as WRONG_ANSWER. It passed 5 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Count the number of distinct sequences a1, a2, ..., an (1 ≤ ai) consisting of positive integers such that gcd(a1, a2, ..., an) = x and $$\sum_{i=1}^{n}a_{i}=y$$. As this number could be large, print the answer modulo 10^{9} + 7.

gcd here means the greatest common divisor.

## Input

The only line contains two positive integers x and y (1 ≤ x, y ≤ 10^{9}).

## Output

Print the number of such sequences modulo 10^{9} + 7.


## Note

There are three suitable sequences in the first test: (3, 3, 3), (3, 6), (6, 3).

There are no suitable sequences in the second test.

## Samples

Sample 1 input:
3 9

Sample 1 output:
3

Sample 2 input:
5 8

Sample 2 output:
0

## Teacher feedback

try again
