# 166/E: Tetrahedron

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 140122282 as COMPILATION_ERROR. It passed 0 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given a tetrahedron. Let's mark its vertices with letters A, B, C and D correspondingly.

An ant is standing in the vertex D of the tetrahedron. The ant is quite active and he wouldn't stay idle. At each moment of time he makes a step from one vertex to another one along some edge of the tetrahedron. The ant just can't stand on one place.

You do not have to do much to solve the problem: your task is to count the number of ways in which the ant can go from the initial vertex D to itself in exactly n steps. In other words, you are asked to find out the number of different cyclic paths with the length of n from vertex D to itself. As the number can be quite large, you should print it modulo 1000000007 (10^{9} + 7).

## Input

The first line contains the only integer n (1 ≤ n ≤ 10^{7}) — the required length of the cyclic path.

## Output

Print the only integer — the required number of ways modulo 1000000007 (10^{9} + 7).


## Note

The required paths in the first sample are:

- D - A - D
- D - B - D
- D - C - D

## Samples

Sample 1 input:
2

Sample 1 output:
3

Sample 2 input:
4

Sample 2 output:
21

## Teacher feedback

try again
