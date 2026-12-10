# 31/B: Sysadmin Bob

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 98499306 as RUNTIME_ERROR. It passed 7 tests. Fix the program in place. Do not change the file path.

Time limit: 0.5 seconds. Memory limit: 256.0 MB.

## Statement

Email address in Berland is a string of the form A@B, where A and B are arbitrary strings consisting of small Latin letters.

Bob is a system administrator in «Bersoft» company. He keeps a list of email addresses of the company's staff. This list is as a large string, where all addresses are written in arbitrary order, separated by commas. The same address can be written more than once.

Suddenly, because of unknown reasons, all commas in Bob's list disappeared. Now Bob has a string, where all addresses are written one after another without any separators, and there is impossible to determine, where the boundaries between addresses are. Unfortunately, on the same day his chief asked him to bring the initial list of addresses. Now Bob wants to disjoin addresses in some valid way. Help him to do that.

## Input

The first line contains the list of addresses without separators. The length of this string is between 1 and 200, inclusive. The string consists only from small Latin letters and characters «@».

## Output

If there is no list of the valid (according to the Berland rules) email addresses such that after removing all commas it coincides with the given string, output No solution. In the other case, output the list. The same address can be written in this list more than once. If there are several solutions, output any of them.


## Samples

Sample 1 input:
a@aa@a

Sample 1 output:
a@a,a@a

Sample 2 input:
a@a@a

Sample 2 output:
No solution

Sample 3 input:
@aa@a

Sample 3 output:
No solution

## Teacher feedback

try again
