# 501/A: Contest

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 70228634 as WRONG_ANSWER. It passed 16 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Misha and Vasya participated in a Codeforces contest. Unfortunately, each of them solved only one problem, though successfully submitted it at the first attempt. Misha solved the problem that costs a points and Vasya solved the problem that costs b points. Besides, Misha submitted the problem c minutes after the contest started and Vasya submitted the problem d minutes after the contest started. As you know, on Codeforces the cost of a problem reduces as a round continues. That is, if you submit a problem that costs p points t minutes after the contest started, you get $$\max \left( \frac{3p}{10}, p - \frac{p}{250} \times t \right)$$ points.

Misha and Vasya are having an argument trying to find out who got more points. Help them to find out the truth.

## Input

The first line contains four integers a, b, c, d (250 ≤ a, b ≤ 3500, 0 ≤ c, d ≤ 180).

It is guaranteed that numbers a and b are divisible by 250 (just like on any real Codeforces round).

## Output

Output on a single line:

"Misha" (without the quotes), if Misha got more points than Vasya.

"Vasya" (without the quotes), if Vasya got more points than Misha.

"Tie" (without the quotes), if both of them got the same number of points.


## Samples

Sample 1 input:
500 1000 20 30

Sample 1 output:
Vasya

Sample 2 input:
1000 1000 1 1

Sample 2 output:
Tie

Sample 3 input:
1500 1000 176 177

Sample 3 output:
Misha

## Teacher feedback

try again
