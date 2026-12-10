# 938/A: Word Correction

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 47102851 as WRONG_ANSWER. It passed 19 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Victor tries to write his own text editor, with word correction included. However, the rules of word correction are really strange.

Victor thinks that if a word contains two consecutive vowels, then it's kinda weird and it needs to be replaced. So the word corrector works in such a way: as long as there are two consecutive vowels in the word, it deletes the first vowel in a word such that there is another vowel right before it. If there are no two consecutive vowels in the word, it is considered to be correct.

You are given a word s. Can you predict what will it become after correction?

In this problem letters a, e, i, o, u and y are considered to be vowels.

## Input

The first line contains one integer n (1 ≤ n ≤ 100) — the number of letters in word s before the correction.

The second line contains a string s consisting of exactly n lowercase Latin letters — the word before the correction.

## Output

Output the word s after the correction.


## Note

Explanations of the examples:

1. There is only one replace: weird $$\rightarrow$$ werd;
2. No replace needed since there are no two consecutive vowels;
3. aaeaa $$\rightarrow$$ aeaa $$\rightarrow$$ aaa $$\rightarrow$$ aa $$\rightarrow$$ a.

## Samples

Sample 1 input:
5
weird

Sample 1 output:
werd

Sample 2 input:
4
word

Sample 2 output:
word

Sample 3 input:
5
aaeaa

Sample 3 output:
a

## Teacher feedback

try again
