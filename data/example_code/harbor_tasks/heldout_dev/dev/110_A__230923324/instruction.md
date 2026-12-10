# 110/A: Nearly Lucky Number

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 230923324 as WRONG_ANSWER. It passed 19 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Petya loves lucky numbers. We all know that lucky numbers are the positive integers whose decimal representations contain only the lucky digits 4 and 7. For example, numbers 47, 744, 4 are lucky and 5, 17, 467 are not.

Unfortunately, not all numbers are lucky. Petya calls a number nearly lucky if the number of lucky digits in it is a lucky number. He wonders whether number n is a nearly lucky number.

## Input

The only line contains an integer n (1 ≤ n ≤ 10^{18}).

Please do not use the %lld specificator to read or write 64-bit numbers in С++. It is preferred to use the cin, cout streams or the %I64d specificator.

## Output

Print on the single line "YES" if n is a nearly lucky number. Otherwise, print "NO" (without the quotes).


## Note

In the first sample there are 3 lucky digits (first one and last two), so the answer is "NO".

In the second sample there are 7 lucky digits, 7 is lucky number, so the answer is "YES".

In the third sample there are no lucky digits, so the answer is "NO".

## Samples

Sample 1 input:
40047

Sample 1 output:
NO

Sample 2 input:
7747774

Sample 2 output:
YES

Sample 3 input:
1000000000000000000

Sample 3 output:
NO

## Teacher feedback

try again
