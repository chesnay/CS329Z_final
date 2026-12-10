# 760/B: Frodo and pillows

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 75302382 as WRONG_ANSWER. It passed 61 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

n hobbits are planning to spend the night at Frodo's house. Frodo has n beds standing in a row and m pillows (n ≤ m). Each hobbit needs a bed and at least one pillow to sleep, however, everyone wants as many pillows as possible. Of course, it's not always possible to share pillows equally, but any hobbit gets hurt if he has at least two pillows less than some of his neighbors have.

Frodo will sleep on the k-th bed in the row. What is the maximum number of pillows he can have so that every hobbit has at least one pillow, every pillow is given to some hobbit and no one is hurt?

## Input

The only line contain three integers n, m and k (1 ≤ n ≤ m ≤ 10^{9}, 1 ≤ k ≤ n) — the number of hobbits, the number of pillows and the number of Frodo's bed.

## Output

Print single integer — the maximum number of pillows Frodo can have so that no one is hurt.


## Note

In the first example Frodo can have at most two pillows. In this case, he can give two pillows to the hobbit on the first bed, and one pillow to each of the hobbits on the third and the fourth beds.

In the second example Frodo can take at most four pillows, giving three pillows to each of the others.

In the third example Frodo can take three pillows, giving two pillows to the hobbit in the middle and one pillow to the hobbit on the third bed.

## Samples

Sample 1 input:
4 6 2

Sample 1 output:
2

Sample 2 input:
3 10 3

Sample 2 output:
4

Sample 3 input:
3 6 1

Sample 3 output:
3

## Teacher feedback

try again
