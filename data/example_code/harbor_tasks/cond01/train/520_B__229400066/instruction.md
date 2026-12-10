# 520/B: Two Buttons

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 229400066 as COMPILATION_ERROR. It passed 0 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Vasya has found a strange device. On the front panel of a device there are: a red button, a blue button and a display showing some positive integer. After clicking the red button, device multiplies the displayed number by two. After clicking the blue button, device subtracts one from the number on the display. If at some point the number stops being positive, the device breaks down. The display can show arbitrarily large numbers. Initially, the display shows number n.

Bob wants to get number m on the display. What minimum number of clicks he has to make in order to achieve this result?

## Input

The first and the only line of the input contains two distinct integers n and m (1 ≤ n, m ≤ 10^{4}), separated by a space .

## Output

Print a single number — the minimum number of times one needs to push the button required to get the number m out of number n.


## Note

In the first example you need to push the blue button once, and then push the red button once.

In the second example, doubling the number is unnecessary, so we need to push the blue button nine times.

## Samples

Sample 1 input:
4 6

Sample 1 output:
2

Sample 2 input:
10 1

Sample 2 output:
9

## Teacher feedback

try again
