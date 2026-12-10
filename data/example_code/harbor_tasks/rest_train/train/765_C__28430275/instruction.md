# 765/C: Table Tennis Game 2

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 28430275 as WRONG_ANSWER. It passed 25 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 512.0 MB.

## Statement

Misha and Vanya have played several table tennis sets. Each set consists of several serves, each serve is won by one of the players, he receives one point and the loser receives nothing. Once one of the players scores exactly k points, the score is reset and a new set begins.

Across all the sets Misha scored a points in total, and Vanya scored b points. Given this information, determine the maximum number of sets they could have played, or that the situation is impossible.

Note that the game consisted of several complete sets.

## Input

The first line contains three space-separated integers k, a and b (1 ≤ k ≤ 10^{9}, 0 ≤ a, b ≤ 10^{9}, a + b > 0).

## Output

If the situation is impossible, print a single number -1. Otherwise, print the maximum possible number of sets.


## Note

Note that the rules of the game in this problem differ from the real table tennis game, for example, the rule of "balance" (the winning player has to be at least two points ahead to win a set) has no power within the present problem.

## Samples

Sample 1 input:
11 11 5

Sample 1 output:
1

Sample 2 input:
11 2 3

Sample 2 output:
-1

## Teacher feedback

try again
