# 603/B: Moodular Arithmetic

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 26163257 as RUNTIME_ERROR. It passed 0 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

As behooves any intelligent schoolboy, Kevin Sun is studying psycowlogy, cowculus, and cryptcowgraphy at the Bovinia State University (BGU) under Farmer Ivan. During his Mathematics of Olympiads (MoO) class, Kevin was confronted with a weird functional equation and needs your help. For two fixed integers k and p, where p is an odd prime number, the functional equation states that

$$f(kx \mod p) \equiv k \cdot f(x) \mod p$$

for some function $$f: \{0, 1, 2, \cdots, p-1\} \to \{0, 1, 2, \cdots, p-1\}$$. (This equation should hold for any integer x in the range 0 to p - 1, inclusive.)

It turns out that f can actually be many different functions. Instead of finding a solution, Kevin wants you to count the number of distinct functions f that satisfy this equation. Since the answer may be very large, you should print your result modulo 10^{9} + 7.

## Input

The input consists of two space-separated integers p and k (3 ≤ p ≤ 1 000 000, 0 ≤ k ≤ p - 1) on a single line. It is guaranteed that p is an odd prime number.

## Output

Print a single integer, the number of distinct functions f modulo 10^{9} + 7.


## Note

In the first sample, p = 3 and k = 2. The following functions work:

1. f(0) = 0, f(1) = 1, f(2) = 2.
2. f(0) = 0, f(1) = 2, f(2) = 1.
3. f(0) = f(1) = f(2) = 0.

## Samples

Sample 1 input:
3 2

Sample 1 output:
3

Sample 2 input:
5 4

Sample 2 output:
25

## Teacher feedback

try again
