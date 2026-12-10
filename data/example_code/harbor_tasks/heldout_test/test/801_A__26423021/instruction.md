# 801/A: Vicious Keyboard

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 26423021 as WRONG_ANSWER. It passed 35 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Tonio has a keyboard with only two letters, "V" and "K".

One day, he has typed out a string s with only these two letters. He really likes it when the string "VK" appears, so he wishes to change at most one letter in the string (or do no changes) to maximize the number of occurrences of that string. Compute the maximum number of times "VK" can appear as a substring (i. e. a letter "K" right after a letter "V") in the resulting string.

## Input

The first line will contain a string s consisting only of uppercase English letters "V" and "K" with length not less than 1 and not greater than 100.

## Output

Output a single integer, the maximum number of times "VK" can appear as a substring of the given string after changing at most one character.


## Note

For the first case, we do not change any letters. "VK" appears once, which is the maximum number of times it could appear.

For the second case, we can change the second character from a "V" to a "K". This will give us the string "VK". This has one occurrence of the string "VK" as a substring.

For the fourth case, we can change the fourth character from a "K" to a "V". This will give us the string "VKKVKKKKKKVVVVVVVVVK". This has three occurrences of the string "VK" as a substring. We can check no other moves can give us strictly more occurrences.

## Samples

Sample 1 input:
VK

Sample 1 output:
1

Sample 2 input:
VV

Sample 2 output:
1

Sample 3 input:
V

Sample 3 output:
0

Sample 4 input:
VKKKKKKKKKVVVVVVVVVK

Sample 4 output:
3

Sample 5 input:
KVKV

Sample 5 output:
1

## Teacher feedback

try again
