# 897/B: Chtholly's request

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 32885353 as WRONG_ANSWER. It passed 11 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Chtholly has been thinking about a problem for days:

If a number is palindrome and length of its decimal representation without leading zeros is even, we call it a zcy number. A number is palindrome means when written in decimal representation, it contains no leading zeros and reads the same forwards and backwards. For example 12321 and 1221 are palindromes and 123 and 12451 are not. Moreover, 1221 is zcy number and 12321 is not.

Given integers k and p, calculate the sum of the k smallest zcy numbers and output this sum modulo p.

Unfortunately, Willem isn't good at solving this kind of problems, so he asks you for help!

## Input

The first line contains two integers k and p (1 ≤ k ≤ 10^{5}, 1 ≤ p ≤ 10^{9}).

## Output

Output single integer — answer to the problem.


## Note

In the first example, the smallest zcy number is 11, and the second smallest zcy number is 22.

In the second example, $$( 1 1 + 2 2 + 3 3 + 4 4 + 5 5 ) \bmod 3 0 = 1 5$$.

## Samples

Sample 1 input:
2 100

Sample 1 output:
33

Sample 2 input:
5 30

Sample 2 output:
15

## Teacher feedback

try again
