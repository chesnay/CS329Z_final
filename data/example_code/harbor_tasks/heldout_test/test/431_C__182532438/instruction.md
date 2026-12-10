# 431/C: k-Tree

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 182532438 as WRONG_ANSWER. It passed 15 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Quite recently a creative student Lesha had a lecture on trees. After the lecture Lesha was inspired and came up with the tree of his own which he called a k-tree.

A k-tree is an infinite rooted tree where:

- each vertex has exactly k children;
- each edge has some weight;
- if we look at the edges that goes from some vertex to its children (exactly k edges), then their weights will equal 1, 2, 3, ..., k.

The picture below shows a part of a 3-tree.

Help Dima find an answer to his question. As the number of ways can be rather large, print it modulo 1000000007 (10^{9} + 7).

## Input

A single line contains three space-separated integers: n, k and d (1 ≤ n, k ≤ 100; 1 ≤ d ≤ k).

## Output

Print a single integer — the answer to the problem modulo 1000000007 (10^{9} + 7).


## Samples

Sample 1 input:
3 3 2

Sample 1 output:
3

Sample 2 input:
3 3 3

Sample 2 output:
1

Sample 3 input:
4 3 2

Sample 3 output:
6

Sample 4 input:
4 5 2

Sample 4 output:
7

## Teacher feedback

try again
