# 919/E: Congruence Equation

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 34947959 as RUNTIME_ERROR. It passed 0 tests. Fix the program in place. Do not change the file path.

Time limit: 3.0 seconds. Memory limit: 256.0 MB.

## Statement

Given an integer $$$x$$$. Your task is to find out how many positive integers $$$n$$$ ($$$1 \leq n \leq x$$$) satisfy $$$$$$n \cdot a^n \equiv b \quad (\textrm{mod}\;p),$$$$$$ where $$$a, b, p$$$ are all known constants.

## Input

The only line contains four integers $$$a,b,p,x$$$ ($$$2 \leq p \leq 10^6+3$$$, $$$1 \leq a,b < p$$$, $$$1 \leq x \leq 10^{12}$$$). It is guaranteed that $$$p$$$ is a prime.

## Output

Print a single integer: the number of possible answers $$$n$$$.


## Note

In the first sample, we can see that $$$n=2$$$ and $$$n=8$$$ are possible answers.

## Samples

Sample 1 input:
2 3 5 8

Sample 1 output:
2

Sample 2 input:
4 6 7 13

Sample 2 output:
1

Sample 3 input:
233 233 10007 1

Sample 3 output:
1

## Teacher feedback

try again
