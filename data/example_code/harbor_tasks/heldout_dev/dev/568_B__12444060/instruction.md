# 568/B: Symmetric and Transitive

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 12444060 as WRONG_ANSWER. It passed 3 tests. Fix the program in place. Do not change the file path.

Time limit: 1.5 seconds. Memory limit: 256.0 MB.

## Statement

Little Johnny has recently learned about set theory. Now he is studying binary relations. You've probably heard the term "equivalence relation". These relations are very important in many areas of mathematics. For example, the equality of the two numbers is an equivalence relation.

A set ρ of pairs (a, b) of elements of some set A is called a binary relation on set A. For two elements a and b of the set A we say that they are in relation ρ, if pair $$(a,b)\in\rho$$, in this case we use a notation $$a \stackrel{\rho}{\sim} b$$.

Binary relation is equivalence relation, if:

1. It is reflexive (for any a it is true that $$a^{\rho}\approx a$$);
2. It is symmetric (for any a, b it is true that if $$a \stackrel{\rho}{\sim} b$$, then $$b \stackrel{\rho}{\sim} a$$);
3. It is transitive (if $$a \stackrel{\rho}{\sim} b$$ and $$b \sim c$$, than $$a \stackrel{\rho}{\sim} c$$).

Little Johnny is not completely a fool and he noticed that the first condition is not necessary! Here is his "proof":

Take any two elements, a and b. If $$a \stackrel{\rho}{\sim} b$$, then $$b \stackrel{\rho}{\sim} a$$ (according to property (2)), which means $$a^{\rho}\approx a$$ (according to property (3)).

It's very simple, isn't it? However, you noticed that Johnny's "proof" is wrong, and decided to show him a lot of examples that prove him wrong.

Here's your task: count the number of binary relations over a set of size n such that they are symmetric, transitive, but not an equivalence relations (i.e. they are not reflexive).

Since their number may be very large (not 0, according to Little Johnny), print the remainder of integer division of this number by 109 + 7.

## Input

A single line contains a single integer n (1 ≤ n ≤ 4000).

## Output

In a single line print the answer to the problem modulo 10^{9} + 7.


## Note

If n = 1 there is only one such relation — an empty one, i.e. $$\varphi=\emptyset$$. In other words, for a single element x of set A the following is hold: $$x^{\rho}x^{r}$$.

If n = 2 there are three such relations. Let's assume that set A consists of two elements, x and y. Then the valid relations are $$\varphi=\emptyset$$, ρ = {(x, x)}, ρ = {(y, y)}. It is easy to see that the three listed binary relations are symmetric and transitive relations, but they are not equivalence relations.

## Samples

Sample 1 input:
1

Sample 1 output:
1

Sample 2 input:
2

Sample 2 output:
3

Sample 3 input:
3

Sample 3 output:
10

## Teacher feedback

try again
