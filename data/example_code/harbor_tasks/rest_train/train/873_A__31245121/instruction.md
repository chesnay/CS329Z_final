# 873/A: Chores

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 31245121 as WRONG_ANSWER. It passed 4 tests. Fix the program in place. Do not change the file path.

Time limit: 2.0 seconds. Memory limit: 256.0 MB.

## Statement

Luba has to do n chores today. i-th chore takes ai units of time to complete. It is guaranteed that for every $$i \in [2..n]$$ the condition a_{i} ≥ a_{i-1} is met, so the sequence is sorted.

Also Luba can work really hard on some chores. She can choose not more than k any chores and do each of them in x units of time instead of ai ($${ x < \operatorname* { m i n } _ { i = 1 } ^ { n } a _ { i } }$$).

Luba is very responsible, so she has to do all n chores, and now she wants to know the minimum time she needs to do everything. Luba cannot do two chores simultaneously.

## Input

The first line contains three integers n, k, x (1 ≤ k ≤ n ≤ 100, 1 ≤ x ≤ 99) — the number of chores Luba has to do, the number of chores she can do in x units of time, and the number x itself.

The second line contains n integer numbers ai (2 ≤ ai ≤ 100) — the time Luba has to spend to do i-th chore.

It is guaranteed that $${ x < \operatorname* { m i n } _ { i = 1 } ^ { n } a _ { i } }$$, and for each $$i \in [2..n]$$ a_{i} ≥ a_{i-1}.

## Output

Print one number — minimum time Luba needs to do all n chores.


## Note

In the first example the best option would be to do the third and the fourth chore, spending x = 2 time on each instead of a3 and a4, respectively. Then the answer is 3 + 6 + 2 + 2 = 13.

In the second example Luba can choose any two chores to spend x time on them instead of ai. So the answer is 100·3 + 2·1 = 302.

## Samples

Sample 1 input:
4 2 2
3 6 7 10

Sample 1 output:
13

Sample 2 input:
5 2 1
100 100 100 100 100

Sample 2 output:
302

## Teacher feedback

try again
