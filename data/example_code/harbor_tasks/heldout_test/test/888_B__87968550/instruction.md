# 888/B: Buggy Robot

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 87968550 as WRONG_ANSWER. It passed 17 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Ivan has a robot which is situated on an infinite grid. Initially the robot is standing in the starting cell (0, 0). The robot can process commands. There are four types of commands it can perform:

- U — move from the cell (x, y) to (x, y + 1);
- D — move from (x, y) to (x, y - 1);
- L — move from (x, y) to (x - 1, y);
- R — move from (x, y) to (x + 1, y).

Ivan entered a sequence of n commands, and the robot processed it. After this sequence the robot ended up in the starting cell (0, 0), but Ivan doubts that the sequence is such that after performing it correctly the robot ends up in the same cell. He thinks that some commands were ignored by robot. To acknowledge whether the robot is severely bugged, he needs to calculate the maximum possible number of commands that were performed correctly. Help Ivan to do the calculations!

## Input

The first line contains one number n — the length of sequence of commands entered by Ivan (1 ≤ n ≤ 100).

The second line contains the sequence itself — a string consisting of n characters. Each character can be U, D, L or R.

## Output

Print the maximum possible number of commands from the sequence the robot could perform to end up in the starting cell.


## Samples

Sample 1 input:
4
LDUR

Sample 1 output:
4

Sample 2 input:
5
RRRUU

Sample 2 output:
0

Sample 3 input:
6
LLRRRR

Sample 3 output:
4

## Teacher feedback

try again
