# 507/B: Amr and Pins

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 68372770 as RUNTIME_ERROR. It passed 3 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Amr loves Geometry. One day he came up with a very interesting problem.

Amr has a circle of radius r and center in point (x, y). He wants the circle center to be in new position (x', y').

In one step Amr can put a pin to the border of the circle in a certain point, then rotate the circle around that pin by any angle and finally remove the pin.

Help Amr to achieve his goal in minimum number of steps.

## Input

Input consists of 5 space-separated integers r, x, y, x' y' (1 ≤ r ≤ 10^{5},  - 10^{5} ≤ x, y, x', y' ≤ 10^{5}), circle radius, coordinates of original center of the circle and coordinates of destination center of the circle respectively.

## Output

Output a single integer — minimum number of steps required to move the center of the circle to the destination point.


## Note

In the first sample test the optimal way is to put a pin at point (0, 2) and rotate the circle by 180 degrees counter-clockwise (or clockwise, no matter).

## Samples

Sample 1 input:
2 0 0 0 4

Sample 1 output:
1

Sample 2 input:
1 1 1 4 4

Sample 2 output:
3

Sample 3 input:
4 5 6 5 6

Sample 3 output:
0

## Teacher feedback

try again
