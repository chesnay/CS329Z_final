# 675/A: Infinite Sequence

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 82679312 as WRONG_ANSWER. It passed 31 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Vasya likes everything infinite. Now he is studying the properties of a sequence s, such that its first element is equal to a (s1 = a), and the difference between any two neighbouring elements is equal to c (si - si - 1 = c). In particular, Vasya wonders if his favourite integer b appears in this sequence, that is, there exists a positive integer i, such that si = b. Of course, you are the person he asks for a help.

## Input

The first line of the input contain three integers a, b and c ( - 10^{9} ≤ a, b, c ≤ 10^{9}) — the first element of the sequence, Vasya's favorite number and the difference between any two neighbouring elements of the sequence, respectively.

## Output

If b appears in the sequence s print "YES" (without quotes), otherwise print "NO" (without quotes).


## Note

In the first sample, the sequence starts from integers 1, 4, 7, so 7 is its element.

In the second sample, the favorite integer of Vasya is equal to the first element of the sequence.

In the third sample all elements of the sequence are greater than Vasya's favorite integer.

In the fourth sample, the sequence starts from 0, 50, 100, and all the following elements are greater than Vasya's favorite integer.

## Samples

Sample 1 input:
1 7 3

Sample 1 output:
YES

Sample 2 input:
10 10 0

Sample 2 output:
YES

Sample 3 input:
1 -4 5

Sample 3 output:
NO

Sample 4 input:
0 60 50

Sample 4 output:
NO

## Teacher feedback

try again
