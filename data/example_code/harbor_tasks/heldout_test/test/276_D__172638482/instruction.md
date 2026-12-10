# 276/D: Little Girl and Maximum XOR

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 172638482 as WRONG_ANSWER. It passed 60 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

A little girl loves problems on bitwise operations very much. Here's one of them.

You are given two integers l and r. Let's consider the values of $$a \oplus b$$ for all pairs of integers a and b (l ≤ a ≤ b ≤ r). Your task is to find the maximum value among all considered ones.

Expression $$x \oplus y$$ means applying bitwise excluding or operation to integers x and y. The given operation exists in all modern programming languages, for example, in languages C++ and Java it is represented as "^", in Pascal — as "xor".

## Input

The single line contains space-separated integers l and r (1 ≤ l ≤ r ≤ 10^{18}).

Please, do not use the %lld specifier to read or write 64-bit integers in C++. It is preferred to use the cin, cout streams or the %I64d specifier.

## Output

In a single line print a single integer — the maximum value of $$a \oplus b$$ for all pairs of integers a, b (l ≤ a ≤ b ≤ r).


## Samples

Sample 1 input:
1 2

Sample 1 output:
3

Sample 2 input:
8 16

Sample 2 output:
31

Sample 3 input:
1 1

Sample 3 output:
0

## Teacher feedback

try again
