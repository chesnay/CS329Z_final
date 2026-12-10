# 900/B: Position in Fraction

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 47078737 as WRONG_ANSWER. It passed 17 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

You have a fraction $${ \frac { a } { b } }$$. You need to find the first occurrence of digit c into decimal notation of the fraction after decimal point.

## Input

The first contains three single positive integers a, b, c (1 ≤ a < b ≤ 10^{5}, 0 ≤ c ≤ 9).

## Output

Print position of the first occurrence of digit c into the fraction. Positions are numbered from 1 after decimal point. It there is no such position, print -1.


## Note

The fraction in the first example has the following decimal notation: $${ \frac { 1 } { 2 } } = 0. 5 0 0 ( 0 )$$. The first zero stands on second position.

The fraction in the second example has the following decimal notation: $${ \frac { 2 } { 3 } } = 0. 6 6 6 ( 6 )$$. There is no digit 7 in decimal notation of the fraction.

## Samples

Sample 1 input:
1 2 0

Sample 1 output:
2

Sample 2 input:
2 3 7

Sample 2 output:
-1

## Teacher feedback

try again
