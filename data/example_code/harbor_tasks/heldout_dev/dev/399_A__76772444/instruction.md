# 399/A: Pages

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 76772444 as WRONG_ANSWER. It passed 22 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

User ainta is making a web site. This time he is going to make a navigation of the pages. In his site, there are n pages numbered by integers from 1 to n. Assume that somebody is on the p-th page now. The navigation will look like this:

<< p - k p - k + 1 ... p - 1 (p) p + 1 ... p + k - 1 p + k >>

When someone clicks the button "<<" he is redirected to page 1, and when someone clicks the button ">>" he is redirected to page n. Of course if someone clicks on a number, he is redirected to the corresponding page.

There are some conditions in the navigation:

- If page 1 is in the navigation, the button "<<" must not be printed.
- If page n is in the navigation, the button ">>" must not be printed.
- If the page number is smaller than 1 or greater than n, it must not be printed.

You can see some examples of the navigations. Make a program that prints the navigation.

## Input

The first and the only line contains three integers n, p, k (3 ≤ n ≤ 100; 1 ≤ p ≤ n; 1 ≤ k ≤ n)

## Output

Print the proper navigation. Follow the format of the output from the test samples.


## Samples

Sample 1 input:
17 5 2

Sample 1 output:
<< 3 4 (5) 6 7 >>

Sample 2 input:
6 5 2

Sample 2 output:
<< 3 4 (5) 6

Sample 3 input:
6 1 2

Sample 3 output:
(1) 2 3 >>

Sample 4 input:
6 2 2

Sample 4 output:
1 (2) 3 4 >>

Sample 5 input:
9 6 3

Sample 5 output:
<< 3 4 5 (6) 7 8 9

Sample 6 input:
10 6 3

Sample 6 output:
<< 3 4 5 (6) 7 8 9 >>

Sample 7 input:
8 5 4

Sample 7 output:
1 2 3 4 (5) 6 7 8

## Teacher feedback

try again
