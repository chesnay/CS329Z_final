# 485/A: Factory

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 169740540 as WRONG_ANSWER. It passed 18 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

One industrial factory is reforming working plan. The director suggested to set a mythical detail production norm. If at the beginning of the day there were x details in the factory storage, then by the end of the day the factory has to produce $$x \mod m$$ (remainder after dividing x by m) more details. Unfortunately, no customer has ever bought any mythical detail, so all the details produced stay on the factory.

The board of directors are worried that the production by the given plan may eventually stop (that means that there will be а moment when the current number of details on the factory is divisible by m).

Given the number of details a on the first day and number m check if the production stops at some moment.

## Input

The first line contains two integers a and m (1 ≤ a, m ≤ 10^{5}).

## Output

Print "Yes" (without quotes) if the production will eventually stop, otherwise print "No".


## Samples

Sample 1 input:
1 5

Sample 1 output:
No

Sample 2 input:
3 6

Sample 2 output:
Yes

## Teacher feedback

try again
