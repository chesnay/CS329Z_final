# 414/B: Mashmokh and ACM

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 83169801 as WRONG_ANSWER. It passed 3 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Mashmokh's boss, Bimokh, didn't like Mashmokh. So he fired him. Mashmokh decided to go to university and participate in ACM instead of finding a new job. He wants to become a member of Bamokh's team. In order to join he was given some programming tasks and one week to solve them. Mashmokh is not a very experienced programmer. Actually he is not a programmer at all. So he wasn't able to solve them. That's why he asked you to help him with these tasks. One of these tasks is the following.

A sequence of l integers b1, b2, ..., bl (1 ≤ b1 ≤ b2 ≤ ... ≤ bl ≤ n) is called good if each number divides (without a remainder) by the next number in the sequence. More formally $$b_{i} \mid b_{i+1}$$ for all i (1 ≤ i ≤ l - 1).

Given n and k find the number of good sequences of length k. As the answer can be rather large print it modulo 1000000007 (10^{9} + 7).

## Input

The first line of input contains two space-separated integers n, k (1 ≤ n, k ≤ 2000).

## Output

Output a single integer — the number of good sequences of length k modulo 1000000007 (10^{9} + 7).


## Note

In the first sample the good sequences are: [1, 1], [2, 2], [3, 3], [1, 2], [1, 3].

## Samples

Sample 1 input:
3 2

Sample 1 output:
5

Sample 2 input:
6 4

Sample 2 output:
39

Sample 3 input:
2 1

Sample 3 output:
2

## Teacher feedback

try again
