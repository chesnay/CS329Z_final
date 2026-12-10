# 387/A: George and Sleep

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 209688374 as WRONG_ANSWER. It passed 19 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

George woke up and saw the current time s on the digital clock. Besides, George knows that he has slept for time t.

Help George! Write a program that will, given time s and t, determine the time p when George went to bed. Note that George could have gone to bed yesterday relatively to the current time (see the second test sample).

## Input

The first line contains current time s as a string in the format "hh:mm". The second line contains time t in the format "hh:mm" — the duration of George's sleep. It is guaranteed that the input contains the correct time in the 24-hour format, that is, 00 ≤ hh ≤ 23, 00 ≤ mm ≤ 59.

## Output

In the single line print time p — the time George went to bed in the format similar to the format of the time in the input.


## Note

In the first sample George went to bed at "00:06". Note that you should print the time only in the format "00:06". That's why answers "0:06", "00:6" and others will be considered incorrect.

In the second sample, George went to bed yesterday.

In the third sample, George didn't do to bed at all.

## Samples

Sample 1 input:
05:50
05:44

Sample 1 output:
00:06

Sample 2 input:
00:00
01:00

Sample 2 output:
23:00

Sample 3 input:
00:01
00:00

Sample 3 output:
00:01

## Teacher feedback

try again
