# 821/B: Okabe and Banana Trees

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 28053244 as WRONG_ANSWER. It passed 7 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Okabe needs bananas for one of his experiments for some strange reason. So he decides to go to the forest and cut banana trees.

Consider the point (x, y) in the 2D plane such that x and y are integers and 0 ≤ x, y. There is a tree in such a point, and it has x + y bananas. There are no trees nor bananas in other points. Now, Okabe draws a line with equation $$y = - \frac { x } { m } + b$$. Okabe can select a single rectangle with axis aligned sides with all points on or under the line and cut all the trees in all points that are inside or on the border of this rectangle and take their bananas. Okabe's rectangle can be degenerate; that is, it can be a line segment or even a point.

Help Okabe and find the maximum number of bananas he can get if he chooses the rectangle wisely.

Okabe is sure that the answer does not exceed 10^{18}. You can trust him.

## Input

The first line of input contains two space-separated integers m and b (1 ≤ m ≤ 1000, 1 ≤ b ≤ 10000).

## Output

Print the maximum number of bananas Okabe can get from the trees he cuts.


## Note

The graph above corresponds to sample test 1. The optimal rectangle is shown in red and has 30 bananas.

## Samples

Sample 1 input:
1 5

Sample 1 output:
30

Sample 2 input:
2 3

Sample 2 output:
25

## Teacher feedback

try again
