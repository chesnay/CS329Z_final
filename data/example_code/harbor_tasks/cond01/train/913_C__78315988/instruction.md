# 913/C: Party Lemonade

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 78315988 as RUNTIME_ERROR. It passed 31 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

A New Year party is not a New Year party without lemonade! As usual, you are expecting a lot of guests, and buying lemonade has already become a pleasant necessity.

Your favorite store sells lemonade in bottles of n different volumes at different costs. A single bottle of type i has volume 2i - 1 liters and costs ci roubles. The number of bottles of each type in the store can be considered infinite.

You want to buy at least L liters of lemonade. How many roubles do you have to spend?

## Input

The first line contains two integers n and L (1 ≤ n ≤ 30; 1 ≤ L ≤ 10^{9}) — the number of types of bottles in the store and the required amount of lemonade in liters, respectively.

The second line contains n integers c1, c2, ..., cn (1 ≤ ci ≤ 10^{9}) — the costs of bottles of different types.

## Output

Output a single integer — the smallest number of roubles you have to pay in order to buy at least L liters of lemonade.


## Note

In the first example you should buy one 8-liter bottle for 90 roubles and two 2-liter bottles for 30 roubles each. In total you'll get 12 liters of lemonade for just 150 roubles.

In the second example, even though you need only 3 liters, it's cheaper to buy a single 8-liter bottle for 10 roubles.

In the third example it's best to buy three 1-liter bottles for 10 roubles each, getting three liters for 30 roubles.

## Samples

Sample 1 input:
4 12
20 30 70 90

Sample 1 output:
150

Sample 2 input:
4 3
10000 1000 100 10

Sample 2 output:
10

Sample 3 input:
4 3
10 100 1000 10000

Sample 3 output:
30

Sample 4 input:
5 787787787
123456789 234567890 345678901 456789012 987654321

Sample 4 output:
44981600785557577

## Teacher feedback

try again
