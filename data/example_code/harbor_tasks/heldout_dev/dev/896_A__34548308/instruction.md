# 896/A: Nephren gives a riddle

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 34548308 as WRONG_ANSWER. It passed 4 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Nephren is playing a game with little leprechauns.

She gives them an infinite array of strings, f0... ∞.

f0 is "What are you doing at the end of the world? Are you busy? Will you save us?".

She wants to let more people know about it, so she defines fi =  "What are you doing while sending "f_{i-1}"? Are you busy? Will you send "f_{i-1}"?" for all i ≥ 1.

For example, f1 is

"What are you doing while sending "What are you doing at the end of the world? Are you busy? Will you save us?"? Are you busy? Will you send "What are you doing at the end of the world? Are you busy? Will you save us?"?". Note that the quotes in the very beginning and in the very end are for clarity and are not a part of f1.

It can be seen that the characters in fi are letters, question marks, (possibly) quotation marks and spaces.

Nephren will ask the little leprechauns q times. Each time she will let them find the k-th character of fn. The characters are indexed starting from 1. If fn consists of less than k characters, output '.' (without quotes).

Can you answer her queries?

## Input

The first line contains one integer q (1 ≤ q ≤ 10) — the number of Nephren's questions.

Each of the next q lines describes Nephren's question and contains two integers n and k (0 ≤ n ≤ 10^{5}, 1 ≤ k ≤ 10^{18}).

## Output

One line containing q characters. The i-th character in it should be the answer for the i-th query.


## Note

For the first two examples, refer to f0 and f1 given in the legend.

## Samples

Sample 1 input:
3
1 1
1 2
1 111111111111

Sample 1 output:
Wh.

Sample 2 input:
5
0 69
1 194
1 139
0 47
1 66

Sample 2 output:
abdef

Sample 3 input:
10
4 1825
3 75
3 530
4 1829
4 1651
3 187
4 584
4 255
4 774
2 474

Sample 3 output:
Areyoubusy

## Teacher feedback

try again
