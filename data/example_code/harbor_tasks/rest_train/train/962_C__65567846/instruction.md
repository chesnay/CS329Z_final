# 962/C: Make a Square

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 65567846 as WRONG_ANSWER. It passed 13 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

You are given a positive integer $$$n$$$, written without leading zeroes (for example, the number 04 is incorrect).

In one operation you can delete any digit of the given integer so that the result remains a positive integer without leading zeros.

Determine the minimum number of operations that you need to consistently apply to the given integer $$$n$$$ to make from it the square of some positive integer or report that it is impossible.

An integer $$$x$$$ is the square of some positive integer if and only if $$$x=y^2$$$ for some positive integer $$$y$$$.

## Input

The first line contains a single integer $$$n$$$ ($$$1 \le n \le 2 \cdot 10^{9}$$$). The number is given without leading zeroes.

## Output

If it is impossible to make the square of some positive integer from $$$n$$$, print -1. In the other case, print the minimal number of operations required to do it.


## Note

In the first example we should delete from $$$8314$$$ the digits $$$3$$$ and $$$4$$$. After that $$$8314$$$ become equals to $$$81$$$, which is the square of the integer $$$9$$$.

In the second example the given $$$625$$$ is the square of the integer $$$25$$$, so you should not delete anything.

In the third example it is impossible to make the square from $$$333$$$, so the answer is -1.

## Samples

Sample 1 input:
8314

Sample 1 output:
2

Sample 2 input:
625

Sample 2 output:
0

Sample 3 input:
333

Sample 3 output:
-1

## Teacher feedback

try again
