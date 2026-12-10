# 740/A: Alyona and copybooks

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 48011804 as WRONG_ANSWER. It passed 46 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Little girl Alyona is in a shop to buy some copybooks for school. She study four subjects so she wants to have equal number of copybooks for each of the subjects. There are three types of copybook's packs in the shop: it is possible to buy one copybook for a rubles, a pack of two copybooks for b rubles, and a pack of three copybooks for c rubles. Alyona already has n copybooks.

What is the minimum amount of rubles she should pay to buy such number of copybooks k that n + k is divisible by 4? There are infinitely many packs of any type in the shop. Alyona can buy packs of different type in the same purchase.

## Input

The only line contains 4 integers n, a, b, c (1 ≤ n, a, b, c ≤ 10^{9}).

## Output

Print the minimum amount of rubles she should pay to buy such number of copybooks k that n + k is divisible by 4.


## Note

In the first example Alyona can buy 3 packs of 1 copybook for 3a = 3 rubles in total. After that she will have 4 copybooks which she can split between the subjects equally.

In the second example Alyuna can buy a pack of 2 copybooks for b = 1 ruble. She will have 8 copybooks in total.

In the third example Alyona can split the copybooks she already has between the 4 subject equally, so she doesn't need to buy anything.

In the fourth example Alyona should buy one pack of one copybook.

## Samples

Sample 1 input:
1 1 3 4

Sample 1 output:
3

Sample 2 input:
6 2 1 1

Sample 2 output:
1

Sample 3 input:
4 4 4 4

Sample 3 output:
0

Sample 4 input:
999999999 1000000000 1000000000 1000000000

Sample 4 output:
1000000000

## Teacher feedback

try again
