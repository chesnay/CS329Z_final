# 656/E: Out of Controls

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 17142532 as WRONG_ANSWER. It passed 6 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 64.0 MB.

## Statement

You are given a complete undirected graph. For each pair of vertices you are given the length of the edge that connects them. Find the shortest paths between each pair of vertices in the graph and return the length of the longest of them.

## Input

The first line of the input contains a single integer N (3 ≤ N ≤ 10).

The following N lines each contain N space-separated integers. jth integer in ith line aij is the length of the edge that connects vertices i and j. aij = aji, aii = 0, 1 ≤ aij ≤ 100 for i ≠ j.

## Output

Output the maximum length of the shortest path between any pair of vertices in the graph.


## Note

You're running short of keywords, so you can't use some of them:

## Samples

Sample 1 input:
3
0 1 1
1 0 4
1 4 0

Sample 1 output:
2

Sample 2 input:
4
0 1 2 3
1 0 4 5
2 4 0 6
3 5 6 0

Sample 2 output:
5

## Teacher feedback

try again
