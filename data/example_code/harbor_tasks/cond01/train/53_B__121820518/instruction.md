# 53/B: Blog Photo

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 121820518 as RUNTIME_ERROR. It passed 0 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

One popular blog site edits the uploaded photos like this. It cuts a rectangular area out of them so that the ratio of height to width (i.e. the height / width quotient) can vary from 0.8 to 1.25 inclusively. Besides, at least one side of the cut area should have a size, equal to some power of number 2 (2x for some integer x). If those rules don't indicate the size of the cut are clearly, then the way with which the cut part possesses the largest area is chosen. Of course, both sides of the cut area should be integer. If there are several answers to this problem, you should choose the answer with the maximal height.

## Input

The first line contains a pair of integers h and w (1 ≤ h, w ≤ 10^{9}) which are the height and width of the uploaded photo in pixels.

## Output

Print two integers which are the height and width of the cut area.


## Samples

Sample 1 input:
2 1

Sample 1 output:
1 1

Sample 2 input:
2 2

Sample 2 output:
2 2

Sample 3 input:
5 5

Sample 3 output:
5 4

## Teacher feedback

try again
