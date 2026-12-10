# 450/B: Jzzhu and Sequences

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 153637044 as WRONG_ANSWER. It passed 28 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Jzzhu has invented a kind of sequences, they meet the following property:

$$f_{1} = x; \ f_{2} = y; \ \forall i (i \geq 2), f_{i} = f_{i-1} + f_{i+1}.$$

You are given x and y, please calculate fn modulo 1000000007 (10^{9} + 7).

## Input

The first line contains two integers x and y (|x|, |y| ≤ 10^{9}). The second line contains a single integer n (1 ≤ n ≤ 2·10^{9}).

## Output

Output a single integer representing fn modulo 1000000007 (10^{9} + 7).


## Note

In the first sample, f2 = f1 + f3, 3 = 2 + f3, f3 = 1.

In the second sample, f2 =  - 1;  - 1 modulo (109 + 7) equals (109 + 6).

## Samples

Sample 1 input:
2 3
3

Sample 1 output:
1

Sample 2 input:
0 -1
2

Sample 2 output:
1000000006

## Teacher feedback

try again
