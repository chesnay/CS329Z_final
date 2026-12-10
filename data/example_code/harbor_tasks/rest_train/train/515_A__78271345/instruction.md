# 515/A: Drazil and Date

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 78271345 as WRONG_ANSWER. It passed 14 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Someday, Drazil wanted to go on date with Varda. Drazil and Varda live on Cartesian plane. Drazil's home is located in point (0, 0) and Varda's home is located in point (a, b). In each step, he can move in a unit distance in horizontal or vertical direction. In other words, from position (x, y) he can go to positions (x + 1, y), (x - 1, y), (x, y + 1) or (x, y - 1).

Unfortunately, Drazil doesn't have sense of direction. So he randomly chooses the direction he will go to in each step. He may accidentally return back to his house during his travel. Drazil may even not notice that he has arrived to (a, b) and continue travelling.

Luckily, Drazil arrived to the position (a, b) successfully. Drazil said to Varda: "It took me exactly s steps to travel from my house to yours". But Varda is confused about his words, she is not sure that it is possible to get from (0, 0) to (a, b) in exactly s steps. Can you find out if it is possible for Varda?

## Input

You are given three integers a, b, and s ( - 10^{9} ≤ a, b ≤ 10^{9}, 1 ≤ s ≤ 2·10^{9}) in a single line.

## Output

If you think Drazil made a mistake and it is impossible to take exactly s steps and get from his home to Varda's home, print "No" (without quotes).

Otherwise, print "Yes".


## Note

In fourth sample case one possible route is: $$(0,0)\longrightarrow(0,1)\longrightarrow(0,0)$$.

## Samples

Sample 1 input:
5 5 11

Sample 1 output:
No

Sample 2 input:
10 15 25

Sample 2 output:
Yes

Sample 3 input:
0 5 1

Sample 3 output:
No

Sample 4 input:
0 0 2

Sample 4 output:
Yes

## Teacher feedback

try again
