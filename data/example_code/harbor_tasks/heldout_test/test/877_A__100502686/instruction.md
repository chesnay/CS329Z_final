# 877/A: Alex and broken contest

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 100502686 as WRONG_ANSWER. It passed 45 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

One day Alex was creating a contest about his friends, but accidentally deleted it. Fortunately, all the problems were saved, but now he needs to find them among other problems.

But there are too many problems, to do it manually. Alex asks you to write a program, which will determine if a problem is from this contest by its name.

It is known, that problem is from this contest if and only if its name contains one of Alex's friends' name exactly once. His friends' names are "Danil", "Olya", "Slava", "Ann" and "Nikita".

Names are case sensitive.

## Input

The only line contains string from lowercase and uppercase letters and "_" symbols of length, not more than 100 — the name of the problem.

## Output

Print "YES", if problem is from this contest, and "NO" otherwise.


## Samples

Sample 1 input:
Alex_and_broken_contest

Sample 1 output:
NO

Sample 2 input:
NikitaAndString

Sample 2 output:
YES

Sample 3 input:
Danil_and_Olya

Sample 3 output:
NO

## Teacher feedback

try again
