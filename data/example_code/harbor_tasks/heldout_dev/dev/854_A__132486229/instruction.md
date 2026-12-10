# 854/A: Fraction

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 132486229 as WRONG_ANSWER. It passed 20 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 512.0 MB.

## Statement

Petya is a big fan of mathematics, especially its part related to fractions. Recently he learned that a fraction $$\frac{a}{b}$$ is called proper iff its numerator is smaller than its denominator (a < b) and that the fraction is called irreducible if its numerator and its denominator are coprime (they do not have positive common divisors except 1).

During his free time, Petya thinks about proper irreducible fractions and converts them to decimals using the calculator. One day he mistakenly pressed addition button ( + ) instead of division button (÷) and got sum of numerator and denominator that was equal to n instead of the expected decimal notation.

Petya wanted to restore the original fraction, but soon he realized that it might not be done uniquely. That's why he decided to determine maximum possible proper irreducible fraction $$\frac{a}{b}$$ such that sum of its numerator and denominator equals n. Help Petya deal with this problem.

## Input

In the only line of input there is an integer n (3 ≤ n ≤ 1000), the sum of numerator and denominator of the fraction.

## Output

Output two space-separated positive integers a and b, numerator and denominator of the maximum possible proper irreducible fraction satisfying the given sum.


## Samples

Sample 1 input:
3

Sample 1 output:
1 2

Sample 2 input:
4

Sample 2 output:
1 3

Sample 3 input:
12

Sample 3 output:
5 7

## Teacher feedback

try again
