# 55/B: Smallest number

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 157438161 as WRONG_ANSWER. It passed 15 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Recently, Vladimir got bad mark in algebra again. To avoid such unpleasant events in future he decided to train his arithmetic skills. He wrote four integer numbers a, b, c, d on the blackboard. During each of the next three minutes he took two numbers from the blackboard (not necessarily adjacent) and replaced them with their sum or their product. In the end he got one number. Unfortunately, due to the awful memory he forgot that number, but he remembers four original numbers, sequence of the operations and his surprise because of the very small result. Help Vladimir remember the forgotten number: find the smallest number that can be obtained from the original numbers by the given sequence of operations.

## Input

First line contains four integers separated by space: 0 ≤ a, b, c, d ≤ 1000 — the original numbers. Second line contains three signs ('+' or '*' each) separated by space — the sequence of the operations in the order of performing. ('+' stands for addition, '*' — multiplication)

## Output

Output one integer number — the minimal result which can be obtained.

Please, do not use %lld specificator to read or write 64-bit integers in C++. It is preffered to use cin (also you may use %I64d).


## Samples

Sample 1 input:
1 1 1 1
+ + *

Sample 1 output:
3

Sample 2 input:
2 2 2 2
* * +

Sample 2 output:
8

Sample 3 input:
1 2 3 4
* + +

Sample 3 output:
9

## Teacher feedback

try again
