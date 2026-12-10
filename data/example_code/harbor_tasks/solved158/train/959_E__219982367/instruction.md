# 959/E: Mahmoud and Ehab and the xor-MST

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 219982367 as COMPILATION_ERROR. It passed 0 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Ehab is interested in the bitwise-xor operation and the special graphs. Mahmoud gave him a problem that combines both. He has a complete graph consisting of n vertices numbered from 0 to n - 1. For all 0 ≤ u < v < n, vertex u and vertex v are connected with an undirected edge that has weight $$u \oplus v$$ (where $$\bigcirc$$ is the bitwise-xor operation). Can you find the weight of the minimum spanning tree of that graph?

You can read about complete graphs in https://en.wikipedia.org/wiki/Complete_graph

You can read about the minimum spanning tree in https://en.wikipedia.org/wiki/Minimum_spanning_tree

The weight of the minimum spanning tree is the sum of the weights on the edges included in it.

## Input

The only line contains an integer n (2 ≤ n ≤ 10^{12}), the number of vertices in the graph.

## Output

The only line contains an integer x, the weight of the graph's minimum spanning tree.


## Note

In the first sample:  The weight of the minimum spanning tree is 1+2+1=4.

## Samples

Sample 1 input:
4

Sample 1 output:
4

## Teacher feedback

try again
