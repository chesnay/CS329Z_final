# 53/C: Little Frog

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 76253045 as WRONG_ANSWER. It passed 6 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Once upon a time a little frog whose name was Vasya decided to travel around his home swamp. Overall there are n mounds on the swamp, located on one line. The distance between the neighboring mounds is one meter. Vasya wants to visit all the mounds in one day; besides, he wants to visit each one exactly once. For that he makes a route plan, to decide the order in which to jump on the mounds. Vasya can pick any mound as the first one. He thinks it boring to jump two times at the same distance. That's why he wants any two jumps on his route to have different lengths. Help Vasya the Frog and make the plan for him.

## Input

The single line contains a number n (1 ≤ n ≤ 10^{4}) which is the number of mounds.

## Output

Print n integers pi (1 ≤ pi ≤ n) which are the frog's route plan.

- All the pi's should be mutually different.
- All the |p_{i} - p_{i+1}|'s should be mutually different (1 ≤ i ≤ n - 1).

If there are several solutions, output any.


## Samples

Sample 1 input:
2

Sample 1 output:
1 2

Sample 2 input:
3

Sample 2 output:
1 3 2

## Teacher feedback

try again
