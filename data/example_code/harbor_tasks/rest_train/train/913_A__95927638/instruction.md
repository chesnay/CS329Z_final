# 913/A: Modular Exponentiation

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 95927638 as WRONG_ANSWER. It passed 44 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

The following problem is well-known: given integers n and m, calculate

$$2^n \bmod m$$,

where 2n = 2·2·...·2 (n factors), and $$x \bmod y$$ denotes the remainder of division of x by y.

You are asked to solve the "reverse" problem. Given integers n and m, calculate

$$m \mod 2^n$$.

## Input

The first line contains a single integer n (1 ≤ n ≤ 10^{8}).

The second line contains a single integer m (1 ≤ m ≤ 10^{8}).

## Output

Output a single integer — the value of $$m \mod 2^n$$.


## Note

In the first example, the remainder of division of 42 by 24 = 16 is equal to 10.

In the second example, 58 is divisible by 21 = 2 without remainder, and the answer is 0.

## Samples

Sample 1 input:
4
42

Sample 1 output:
10

Sample 2 input:
1
58

Sample 2 output:
0

Sample 3 input:
98765432
23456789

Sample 3 output:
23456789

## Teacher feedback

try again
