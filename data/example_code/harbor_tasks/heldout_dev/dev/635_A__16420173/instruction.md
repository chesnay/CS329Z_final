# 635/A: Orchestra

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 16420173 as WRONG_ANSWER. It passed 5 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Paul is at the orchestra. The string section is arranged in an r × c rectangular grid and is filled with violinists with the exception of n violists. Paul really likes violas, so he would like to take a picture including at least k of them. Paul can take a picture of any axis-parallel rectangle in the orchestra. Count the number of possible pictures that Paul can take.

Two pictures are considered to be different if the coordinates of corresponding rectangles are different.

## Input

The first line of input contains four space-separated integers r, c, n, k (1 ≤ r, c, n ≤ 10, 1 ≤ k ≤ n) — the number of rows and columns of the string section, the total number of violas, and the minimum number of violas Paul would like in his photograph, respectively.

The next n lines each contain two integers xi and yi (1 ≤ xi ≤ r, 1 ≤ yi ≤ c): the position of the i-th viola. It is guaranteed that no location appears more than once in the input.

## Output

Print a single integer — the number of photographs Paul can take which include at least k violas.


## Note

We will use '*' to denote violinists and '#' to denote violists.

In the first sample, the orchestra looks as follows

In the second sample, the orchestra looks as follows

In the third sample, the orchestra looks the same as in the second sample.

## Samples

Sample 1 input:
2 2 1 1
1 2

Sample 1 output:
4

Sample 2 input:
3 2 3 3
1 1
3 1
2 2

Sample 2 output:
1

Sample 3 input:
3 2 3 2
1 1
3 1
2 2

Sample 3 output:
4

## Teacher feedback

try again
