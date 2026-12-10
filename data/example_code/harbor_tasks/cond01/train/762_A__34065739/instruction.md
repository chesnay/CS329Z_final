# 762/A: k-th divisor

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 34065739 as WRONG_ANSWER. It passed 26 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given two integers n and k. Find k-th smallest divisor of n, or report that it doesn't exist.

Divisor of n is any such natural number, that n can be divided by it without remainder.

## Input

The first line contains two integers n and k (1 ≤ n ≤ 10^{15}, 1 ≤ k ≤ 10^{9}).

## Output

If n has less than k divisors, output -1.

Otherwise, output the k-th smallest divisor of n.


## Note

In the first example, number 4 has three divisors: 1, 2 and 4. The second one is 2.

In the second example, number 5 has only two divisors: 1 and 5. The third divisor doesn't exist, so the answer is -1.

## Samples

Sample 1 input:
4 2

Sample 1 output:
2

Sample 2 input:
5 3

Sample 2 output:
-1

Sample 3 input:
12 5

Sample 3 output:
6

## Teacher feedback

try again
