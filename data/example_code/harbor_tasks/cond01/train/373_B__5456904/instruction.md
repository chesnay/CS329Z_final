# 373/B: Making Sequences is Fun

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 5456904 as WRONG_ANSWER. It passed 34 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

We'll define S(n) for positive integer n as follows: the number of the n's digits in the decimal base. For example, S(893) = 3, S(114514) = 6.

You want to make a consecutive integer sequence starting from number m (m, m + 1, ...). But you need to pay S(n)·k to add the number n to the sequence.

You can spend a cost up to w, and you want to make the sequence as long as possible. Write a program that tells sequence's maximum length.

## Input

The first line contains three integers w (1 ≤ w ≤ 1016), m (1 ≤ m ≤ 1016), k (1 ≤ k ≤ 10^{9}).

Please, do not write the %lld specifier to read or write 64-bit integers in C++. It is preferred to use the cin, cout streams or the %I64d specifier.

## Output

The first line should contain a single integer — the answer to the problem.


## Samples

Sample 1 input:
9 1 1

Sample 1 output:
9

Sample 2 input:
77 7 7

Sample 2 output:
7

Sample 3 input:
114 5 14

Sample 3 output:
6

Sample 4 input:
1 1 2

Sample 4 output:
0

## Teacher feedback

try again
