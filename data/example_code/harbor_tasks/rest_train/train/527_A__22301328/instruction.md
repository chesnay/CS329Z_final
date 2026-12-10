# 527/A: Playing with Paper

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 22301328 as WRONG_ANSWER. It passed 8 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

One day Vasya was sitting on a not so interesting Maths lesson and making an origami from a rectangular a mm  ×  b mm sheet of paper (a > b). Usually the first step in making an origami is making a square piece of paper from the rectangular sheet by folding the sheet along the bisector of the right angle, and cutting the excess part.

After making a paper ship from the square piece, Vasya looked on the remaining (a - b) mm  ×  b mm strip of paper. He got the idea to use this strip of paper in the same way to make an origami, and then use the remainder (if it exists) and so on. At the moment when he is left with a square piece of paper, he will make the last ship from it and stop.

Can you determine how many ships Vasya will make during the lesson?

## Input

The first line of the input contains two integers a, b (1 ≤ b < a ≤ 10^{12}) — the sizes of the original sheet of paper.

## Output

Print a single integer — the number of ships that Vasya will make.


## Note

Pictures to the first and second sample test.

## Samples

Sample 1 input:
2 1

Sample 1 output:
2

Sample 2 input:
10 7

Sample 2 output:
6

Sample 3 input:
1000000000000 1

Sample 3 output:
1000000000000

## Teacher feedback

try again
