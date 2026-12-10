# 894/B: Ralph And His Magic Field

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 86349704 as WRONG_ANSWER. It passed 15 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Ralph has a magic field which is divided into n × m blocks. That is to say, there are n rows and m columns on the field. Ralph can put an integer in each block. However, the magic field doesn't always work properly. It works only if the product of integers in each row and each column equals to k, where k is either 1 or -1.

Now Ralph wants you to figure out the number of ways to put numbers in each block in such a way that the magic field works properly. Two ways are considered different if and only if there exists at least one block where the numbers in the first way and in the second way are different. You are asked to output the answer modulo 1000000007 = 109 + 7.

Note that there is no range of the numbers to put in the blocks, but we can prove that the answer is not infinity.

## Input

The only line contains three integers n, m and k (1 ≤ n, m ≤ 10^{18}, k is either 1 or -1).

## Output

Print a single number denoting the answer modulo 1000000007.


## Note

In the first example the only way is to put -1 into the only block.

In the second example the only way is to put 1 into every block.

## Samples

Sample 1 input:
1 1 -1

Sample 1 output:
1

Sample 2 input:
1 3 1

Sample 2 output:
1

Sample 3 input:
3 3 -1

Sample 3 output:
16

## Teacher feedback

try again
