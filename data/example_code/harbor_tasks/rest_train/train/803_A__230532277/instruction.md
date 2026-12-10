# 803/A: Maximal Binary Matrix

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 230532277 as WRONG_ANSWER. It passed 163 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given matrix with n rows and n columns filled with zeroes. You should put k ones in it in such a way that the resulting matrix is symmetrical with respect to the main diagonal (the diagonal that goes from the top left to the bottom right corner) and is lexicographically maximal.

One matrix is lexicographically greater than the other if the first different number in the first different row from the top in the first matrix is greater than the corresponding number in the second one.

If there exists no such matrix then output -1.

## Input

The first line consists of two numbers n and k (1 ≤ n ≤ 100, 0 ≤ k ≤ 10^{6}).

## Output

If the answer exists then output resulting matrix. Otherwise output -1.


## Samples

Sample 1 input:
2 1

Sample 1 output:
1 0
0 0

Sample 2 input:
3 2

Sample 2 output:
1 0 0
0 1 0
0 0 0

Sample 3 input:
2 5

Sample 3 output:
-1

## Teacher feedback

try again
