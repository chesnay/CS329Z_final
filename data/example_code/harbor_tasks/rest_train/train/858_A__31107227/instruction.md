# 858/A: k-rounding

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 31107227 as WRONG_ANSWER. It passed 69 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

For a given positive integer n denote its k-rounding as the minimum positive integer x, such that x ends with k or more zeros in base 10 and is divisible by n.

For example, 4-rounding of 375 is 375·80 = 30000. 30000 is the minimum integer such that it ends with 4 or more zeros and is divisible by 375.

Write a program that will perform the k-rounding of n.

## Input

The only line contains two integers n and k (1 ≤ n ≤ 10^{9}, 0 ≤ k ≤ 8).

## Output

Print the k-rounding of n.


## Samples

Sample 1 input:
375 4

Sample 1 output:
30000

Sample 2 input:
10000 1

Sample 2 output:
10000

Sample 3 input:
38101 0

Sample 3 output:
38101

Sample 4 input:
123456789 8

Sample 4 output:
12345678900000000

## Teacher feedback

try again
