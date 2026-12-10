# 43/B: Letter

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 167028524 as RUNTIME_ERROR. It passed 4 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Vasya decided to write an anonymous letter cutting the letters out of a newspaper heading. He knows heading s1 and text s2 that he wants to send. Vasya can use every single heading letter no more than once. Vasya doesn't have to cut the spaces out of the heading — he just leaves some blank space to mark them. Help him; find out if he will manage to compose the needed text.

## Input

The first line contains a newspaper heading s1. The second line contains the letter text s2. s1 и s2 are non-empty lines consisting of spaces, uppercase and lowercase Latin letters, whose lengths do not exceed 200 symbols. The uppercase and lowercase letters should be differentiated. Vasya does not cut spaces out of the heading.

## Output

If Vasya can write the given anonymous letter, print YES, otherwise print NO


## Samples

Sample 1 input:
Instead of dogging Your footsteps it disappears but you dont notice anything
where is your dog

Sample 1 output:
NO

Sample 2 input:
Instead of dogging Your footsteps it disappears but you dont notice anything
Your dog is upstears

Sample 2 output:
YES

Sample 3 input:
Instead of dogging your footsteps it disappears but you dont notice anything
Your dog is upstears

Sample 3 output:
NO

Sample 4 input:
abcdefg hijk
k j i h g f e d c b a

Sample 4 output:
YES

## Teacher feedback

try again
