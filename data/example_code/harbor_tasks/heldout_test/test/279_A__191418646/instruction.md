# 279/A: Point on Spiral

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 191418646 as WRONG_ANSWER. It passed 19 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Valera the horse lives on a plane. The Cartesian coordinate system is defined on this plane. Also an infinite spiral is painted on the plane. The spiral consists of segments: [(0, 0), (1, 0)], [(1, 0), (1, 1)], [(1, 1), ( - 1, 1)], [( - 1, 1), ( - 1,  - 1)], [( - 1,  - 1), (2,  - 1)], [(2,  - 1), (2, 2)] and so on. Thus, this infinite spiral passes through each integer point of the plane.

Valera the horse lives on the plane at coordinates (0, 0). He wants to walk along the spiral to point (x, y). Valera the horse has four legs, so he finds turning very difficult. Count how many times he will have to turn if he goes along a spiral from point (0, 0) to point (x, y).

## Input

The first line contains two space-separated integers x and y (|x|, |y| ≤ 100).

## Output

Print a single integer, showing how many times Valera has to turn.


## Samples

Sample 1 input:
0 0

Sample 1 output:
0

Sample 2 input:
1 0

Sample 2 output:
0

Sample 3 input:
0 1

Sample 3 output:
2

Sample 4 input:
-1 -1

Sample 4 output:
3

## Teacher feedback

try again
