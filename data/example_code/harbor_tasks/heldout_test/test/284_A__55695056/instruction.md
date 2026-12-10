# 284/A: Cows and Primitive Roots

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 55695056 as WRONG_ANSWER. It passed 8 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

The cows have just learned what a primitive root is! Given a prime p, a primitive root $$\bmod p$$ is an integer x (1 ≤ x < p) such that none of integers x - 1, x^{2} - 1, ..., x^{p-2} - 1 are divisible by p, but x^{p-1} - 1 is.

Unfortunately, computing primitive roots can be time consuming, so the cows need your help. Given a prime p, help the cows find the number of primitive roots $$\bmod p$$.

## Input

The input contains a single line containing an integer p (2 ≤ p < 2000). It is guaranteed that p is a prime.

## Output

Output on a single line the number of primitive roots $$\bmod p$$.


## Note

The only primitive root $$\bmod 3$$ is 2.

The primitive roots $$\bmod 5$$ are 2 and 3.

## Samples

Sample 1 input:
3

Sample 1 output:
1

Sample 2 input:
5

Sample 2 output:
2

## Teacher feedback

try again
