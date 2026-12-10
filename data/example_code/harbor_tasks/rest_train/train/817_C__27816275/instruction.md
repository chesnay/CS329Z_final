# 817/C: Really Big Numbers

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 27816275 as WRONG_ANSWER. It passed 61 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Ivan likes to learn different things about numbers, but he is especially interested in really big numbers. Ivan thinks that a positive integer number x is really big if the difference between x and the sum of its digits (in decimal representation) is not less than s. To prove that these numbers may have different special properties, he wants to know how rare (or not rare) they are — in fact, he needs to calculate the quantity of really big numbers that are not greater than n.

Ivan tried to do the calculations himself, but soon realized that it's too difficult for him. So he asked you to help him in calculations.

## Input

The first (and the only) line contains two integers n and s (1 ≤ n, s ≤ 10^{18}).

## Output

Print one integer — the quantity of really big numbers that are not greater than n.


## Note

In the first example numbers 10, 11 and 12 are really big.

In the second example there are no really big numbers that are not greater than 25 (in fact, the first really big number is 30: 30 - 3 ≥ 20).

In the third example 10 is the only really big number (10 - 1 ≥ 9).

## Samples

Sample 1 input:
12 1

Sample 1 output:
3

Sample 2 input:
25 20

Sample 2 output:
0

Sample 3 input:
10 9

Sample 3 output:
1

## Teacher feedback

try again
