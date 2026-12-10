# 510/A: Fox And Snake

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 212061038 as WRONG_ANSWER. It passed 8 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Fox Ciel starts to learn programming. The first task is drawing a fox! However, that turns out to be too hard for a beginner, so she decides to draw a snake instead.

A snake is a pattern on a n by m table. Denote c-th cell of r-th row as (r, c). The tail of the snake is located at (1, 1), then it's body extends to (1, m), then goes down 2 rows to (3, m), then goes left to (3, 1) and so on.

Your task is to draw this snake for Fox Ciel: the empty cells should be represented as dot characters ('.') and the snake cells should be filled with number signs ('#').

Consider sample tests in order to understand the snake pattern.

## Input

The only line contains two integers: n and m (3 ≤ n, m ≤ 50).

n is an odd number.

## Output

Output n lines. Each line should contain a string consisting of m characters. Do not output spaces.


## Samples

Sample 1 input:
3 3

Sample 1 output:
###
..#
###

Sample 2 input:
3 4

Sample 2 output:
####
...#
####

Sample 3 input:
5 3

Sample 3 output:
###
..#
###
#..
###

Sample 4 input:
9 9

Sample 4 output:
#########
........#
#########
#........
#########
........#
#########
#........
#########

## Teacher feedback

try again
