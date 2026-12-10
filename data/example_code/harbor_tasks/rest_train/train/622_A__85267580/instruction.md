# 622/A: Infinite Sequence

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 85267580 as WRONG_ANSWER. It passed 11 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Consider the infinite sequence of integers: 1, 1, 2, 1, 2, 3, 1, 2, 3, 4, 1, 2, 3, 4, 5.... The sequence is built in the following way: at first the number 1 is written out, then the numbers from 1 to 2, then the numbers from 1 to 3, then the numbers from 1 to 4 and so on. Note that the sequence contains numbers, not digits. For example number 10 first appears in the sequence in position 55 (the elements are numerated from one).

Find the number on the n-th position of the sequence.

## Input

The only line contains integer n (1 ≤ n ≤ 1014) — the position of the number to find.

Note that the given number is too large, so you should use 64-bit integer type to store it. In C++ you can use the long long integer type and in Java you can use long integer type.

## Output

Print the element in the n-th position of the sequence (the elements are numerated from one).


## Samples

Sample 1 input:
3

Sample 1 output:
2

Sample 2 input:
5

Sample 2 output:
2

Sample 3 input:
10

Sample 3 output:
4

Sample 4 input:
55

Sample 4 output:
10

Sample 5 input:
56

Sample 5 output:
1

## Teacher feedback

try again
