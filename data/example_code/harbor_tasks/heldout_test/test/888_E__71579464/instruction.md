# 888/E: Maximum Subsequence

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 71579464 as WRONG_ANSWER. It passed 5 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given an array a consisting of n integers, and additionally an integer m. You have to choose some sequence of indices b1, b2, ..., bk (1 ≤ b1 < b2 < ... < bk ≤ n) in such a way that the value of $$\sum_{i=1}^{k} a_{b_i} \bmod m$$ is maximized. Chosen sequence can be empty.

Print the maximum possible value of $$\sum_{i=1}^{k} a_{b_i} \bmod m$$.

## Input

The first line contains two integers n and m (1 ≤ n ≤ 35, 1 ≤ m ≤ 10^{9}).

The second line contains n integers a1, a2, ..., an (1 ≤ ai ≤ 10^{9}).

## Output

Print the maximum possible value of $$\sum_{i=1}^{k} a_{b_i} \bmod m$$.


## Note

In the first example you can choose a sequence b = {1, 2}, so the sum $$\sum_{i=1}^{k}a_{bi}$$ is equal to 7 (and that's 3 after taking it modulo 4).

In the second example you can choose a sequence b = {3}.

## Samples

Sample 1 input:
4 4
5 2 4 1

Sample 1 output:
3

Sample 2 input:
3 20
199 41 299

Sample 2 output:
19

## Teacher feedback

try again
