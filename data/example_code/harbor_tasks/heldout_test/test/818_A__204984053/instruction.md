# 818/A: Diplomas and Certificates

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 204984053 as WRONG_ANSWER. It passed 11 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

There are n students who have taken part in an olympiad. Now it's time to award the students.

Some of them will receive diplomas, some wiil get certificates, and others won't receive anything. Students with diplomas and certificates are called winners. But there are some rules of counting the number of diplomas and certificates. The number of certificates must be exactly k times greater than the number of diplomas. The number of winners must not be greater than half of the number of all students (i.e. not be greater than half of n). It's possible that there are no winners.

You have to identify the maximum possible number of winners, according to these rules. Also for this case you have to calculate the number of students with diplomas, the number of students with certificates and the number of students who are not winners.

## Input

The first (and the only) line of input contains two integers n and k (1 ≤ n, k ≤ 10^{12}), where n is the number of students and k is the ratio between the number of certificates and the number of diplomas.

## Output

Output three numbers: the number of students with diplomas, the number of students with certificates and the number of students who are not winners in case when the number of winners is maximum possible.

It's possible that there are no winners.


## Samples

Sample 1 input:
18 2

Sample 1 output:
3 6 9

Sample 2 input:
9 10

Sample 2 output:
0 0 9

Sample 3 input:
1000000000000 5

Sample 3 output:
83333333333 416666666665 500000000002

Sample 4 input:
1000000000000 499999999999

Sample 4 output:
1 499999999999 500000000000

## Teacher feedback

try again
