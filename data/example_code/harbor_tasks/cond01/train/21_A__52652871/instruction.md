# 21/A: Jabber ID

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 52652871 as WRONG_ANSWER. It passed 83 tests. Fix the program in place. Do not change the file path.

Time limit: 0.5 seconds. Memory limit: 256.0 MB.

## Statement

Jabber ID on the national Berland service «Babber» has a form <username>@<hostname>[/resource], where

- <username> — is a sequence of Latin letters (lowercase or uppercase), digits or underscores characters «_», the length of <username> is between 1 and 16, inclusive.
- <hostname> — is a sequence of word separated by periods (characters «.»), where each word should contain only characters allowed for <username>, the length of each word is between 1 and 16, inclusive. The length of <hostname> is between 1 and 32, inclusive.
- <resource> — is a sequence of Latin letters (lowercase or uppercase), digits or underscores characters «_», the length of <resource> is between 1 and 16, inclusive.

The content of square brackets is optional — it can be present or can be absent.

There are the samples of correct Jabber IDs: [email protected], [email protected]/contest.

Your task is to write program which checks if given string is a correct Jabber ID.

## Input

The input contains of a single line. The line has the length between 1 and 100 characters, inclusive. Each characters has ASCII-code between 33 and 127, inclusive.

## Output

Print YES or NO.


## Samples

Sample 1 input:
[email protected]

Sample 1 output:
YES

Sample 2 input:
[email protected]
/contest.icpc/12

Sample 2 output:
NO

## Teacher feedback

try again
