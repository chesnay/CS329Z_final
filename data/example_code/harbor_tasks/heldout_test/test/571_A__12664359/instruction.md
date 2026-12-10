# 571/A: Lengthening Sticks

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 12664359 as WRONG_ANSWER. It passed 5 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given three sticks with positive integer lengths of a, b, and c centimeters. You can increase length of some of them by some positive integer number of centimeters (different sticks can be increased by a different length), but in total by at most l centimeters. In particular, it is allowed not to increase the length of any stick.

Determine the number of ways to increase the lengths of some sticks so that you can form from them a non-degenerate (that is, having a positive area) triangle. Two ways are considered different, if the length of some stick is increased by different number of centimeters in them.

## Input

The single line contains 4 integers a, b, c, l (1 ≤ a, b, c ≤ 3·10^{5}, 0 ≤ l ≤ 3·10^{5}).

## Output

Print a single integer — the number of ways to increase the sizes of the sticks by the total of at most l centimeters, so that you can make a non-degenerate triangle from it.


## Note

In the first sample test you can either not increase any stick or increase any two sticks by 1 centimeter.

In the second sample test you can increase either the first or the second stick by one centimeter. Note that the triangle made from the initial sticks is degenerate and thus, doesn't meet the conditions.

## Samples

Sample 1 input:
1 1 1 2

Sample 1 output:
4

Sample 2 input:
1 2 3 1

Sample 2 output:
2

Sample 3 input:
10 2 1 7

Sample 3 output:
0

## Teacher feedback

try again
