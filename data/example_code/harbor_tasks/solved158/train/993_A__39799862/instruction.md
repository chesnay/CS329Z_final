# 993/A: Two Squares

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 39799862 as WRONG_ANSWER. It passed 86 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given two squares, one with sides parallel to the coordinate axes, and another one with sides at 45 degrees to the coordinate axes. Find whether the two squares intersect.

The interior of the square is considered to be part of the square, i.e. if one square is completely inside another, they intersect. If the two squares only share one common point, they are also considered to intersect.

## Input

The input data consists of two lines, one for each square, both containing 4 pairs of integers. Each pair represents coordinates of one vertex of the square. Coordinates within each line are either in clockwise or counterclockwise order.

The first line contains the coordinates of the square with sides parallel to the coordinate axes, the second line contains the coordinates of the square at 45 degrees.

All the values are integer and between $$$-100$$$ and $$$100$$$.

## Output

Print "Yes" if squares intersect, otherwise print "No".

You can print each letter in any case (upper or lower).


## Note

In the first example the second square lies entirely within the first square, so they do intersect.

In the second sample squares do not have any points in common.

Here are images corresponding to the samples:

## Samples

Sample 1 input:
0 0 6 0 6 6 0 6
1 3 3 5 5 3 3 1

Sample 1 output:
YES

Sample 2 input:
0 0 6 0 6 6 0 6
7 3 9 5 11 3 9 1

Sample 2 output:
NO

Sample 3 input:
6 0 6 6 0 6 0 0
7 4 4 7 7 10 10 7

Sample 3 output:
YES

## Teacher feedback

try again
