# 342/C: Cupboard and Balloons

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 38565259 as WRONG_ANSWER. It passed 17 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

A girl named Xenia has a cupboard that looks like an arc from ahead. The arc is made of a semicircle with radius r (the cupboard's top) and two walls of height h (the cupboard's sides). The cupboard's depth is r, that is, it looks like a rectangle with base r and height h + r from the sides. The figure below shows what the cupboard looks like (the front view is on the left, the side view is on the right).

Xenia got lots of balloons for her birthday. The girl hates the mess, so she wants to store the balloons in the cupboard. Luckily, each balloon is a sphere with radius $$\frac{7}{2}$$. Help Xenia calculate the maximum number of balloons she can put in her cupboard.

You can say that a balloon is in the cupboard if you can't see any part of the balloon on the left or right view. The balloons in the cupboard can touch each other. It is not allowed to squeeze the balloons or deform them in any way. You can assume that the cupboard's walls are negligibly thin.

## Input

The single line contains two integers r, h (1 ≤ r, h ≤ 10^{7}).

## Output

Print a single integer — the maximum number of balloons Xenia can put in the cupboard.


## Samples

Sample 1 input:
1 1

Sample 1 output:
3

Sample 2 input:
1 2

Sample 2 output:
5

Sample 3 input:
2 1

Sample 3 output:
2

## Teacher feedback

try again
