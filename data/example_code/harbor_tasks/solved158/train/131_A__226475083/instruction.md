# 131/A: cAPS lOCK

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 226475083 as WRONG_ANSWER. It passed 30 tests. Fix the program in place. Do not change the file path.

Time limit: 0.5 seconds. Memory limit: 256.0 MB.

## Statement

wHAT DO WE NEED cAPS LOCK FOR?

Caps lock is a computer keyboard key. Pressing it sets an input mode in which typed letters are capital by default. If it is pressed by accident, it leads to accidents like the one we had in the first passage.

Let's consider that a word has been typed with the Caps lock key accidentally switched on, if:

- either it only contains uppercase letters;
- or all letters except for the first one are uppercase.

In this case we should automatically change the case of all letters. For example, the case of the letters that form words "hELLO", "HTTP", "z" should be changed.

Write a program that applies the rule mentioned above. If the rule cannot be applied, the program should leave the word unchanged.

## Input

The first line of the input data contains a word consisting of uppercase and lowercase Latin letters. The word's length is from 1 to 100 characters, inclusive.

## Output

Print the result of the given word's processing.


## Samples

Sample 1 input:
cAPS

Sample 1 output:
Caps

Sample 2 input:
Lock

Sample 2 output:
Lock

## Teacher feedback

try again
