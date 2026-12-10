# 869/B: The Eternal Immortality

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 55871946 as WRONG_ANSWER. It passed 47 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Even if the world is full of counterfeits, I still regard it as wonderful.

Pile up herbs and incense, and arise again from the flames and ashes of its predecessor — as is known to many, the phoenix does it like this.

The phoenix has a rather long lifespan, and reincarnates itself once every a! years. Here a! denotes the factorial of integer a, that is, a! = 1 × 2 × ... × a. Specifically, 0! = 1.

Koyomi doesn't care much about this, but before he gets into another mess with oddities, he is interested in the number of times the phoenix will reincarnate in a timespan of b! years, that is, $$\frac{6!}{a!}$$. Note that when b ≥ a this value is always integer.

As the answer can be quite large, it would be enough for Koyomi just to know the last digit of the answer in decimal representation. And you're here to provide Koyomi with this knowledge.

## Input

The first and only line of input contains two space-separated integers a and b (0 ≤ a ≤ b ≤ 10^{18}).

## Output

Output one line containing a single decimal digit — the last digit of the value that interests Koyomi.


## Note

In the first example, the last digit of $$\frac{4!}{2!} = 12$$ is 2;

In the second example, the last digit of $$\frac{10!}{0!} = 3628800$$ is 0;

In the third example, the last digit of $$\frac{109!}{107!} = 11772$$ is 2.

## Samples

Sample 1 input:
2 4

Sample 1 output:
2

Sample 2 input:
0 10

Sample 2 output:
0

Sample 3 input:
107 109

Sample 3 output:
2

## Teacher feedback

try again
