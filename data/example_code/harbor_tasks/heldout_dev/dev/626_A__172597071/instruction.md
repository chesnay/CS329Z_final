# 626/A: Robot Sequence

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 172597071 as WRONG_ANSWER. It passed 7 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Calvin the robot lies in an infinite rectangular grid. Calvin's source code contains a list of n commands, each either 'U', 'R', 'D', or 'L' — instructions to move a single square up, right, down, or left, respectively. How many ways can Calvin execute a non-empty contiguous substrings of commands and return to the same square he starts in? Two substrings are considered different if they have different starting or ending indices.

## Input

The first line of the input contains a single positive integer, n (1 ≤ n ≤ 200) — the number of commands.

The next line contains n characters, each either 'U', 'R', 'D', or 'L' — Calvin's source code.

## Output

Print a single integer — the number of contiguous substrings that Calvin can execute and return to his starting square.


## Note

In the first case, the entire source code works, as well as the "RL" substring in the second and third characters.

Note that, in the third case, the substring "LR" appears three times, and is therefore counted three times to the total result.

## Samples

Sample 1 input:
6
URLLDR

Sample 1 output:
2

Sample 2 input:
4
DLUU

Sample 2 output:
0

Sample 3 input:
7
RLRLRLR

Sample 3 output:
12

## Teacher feedback

try again
