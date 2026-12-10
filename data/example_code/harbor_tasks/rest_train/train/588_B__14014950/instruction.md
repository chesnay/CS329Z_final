# 588/B: Duff in Love

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 14014950 as WRONG_ANSWER. It passed 50 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Duff is in love with lovely numbers! A positive integer x is called lovely if and only if there is no such positive integer a > 1 such that a2 is a divisor of x.

Malek has a number store! In his store, he has only divisors of positive integer n (and he has all of them). As a birthday present, Malek wants to give her a lovely number from his store. He wants this number to be as big as possible.

Malek always had issues in math, so he asked for your help. Please tell him what is the biggest lovely number in his store.

## Input

The first and only line of input contains one integer, n (1 ≤ n ≤ 10^{12}).

## Output

Print the answer in one line.


## Note

In first sample case, there are numbers 1, 2, 5 and 10 in the shop. 10 isn't divisible by any perfect square, so 10 is lovely.

In second sample case, there are numbers 1, 2, 3, 4, 6 and 12 in the shop. 12 is divisible by 4 = 22, so 12 is not lovely, while 6 is indeed lovely.

## Samples

Sample 1 input:
10

Sample 1 output:
10

Sample 2 input:
12

Sample 2 output:
6

## Teacher feedback

try again
