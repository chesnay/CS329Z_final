# 343/A: Rational Resistance

Your Python 3 program is `/app/solution.py`. It reads standard input and writes the answer to standard output.

Codeforces judged submission 27104880 as WRONG_ANSWER. It passed 32 tests. Fix the program in place. Do not change the file path.

Time limit: 1.0 seconds. Memory limit: 256.0 MB.

## Statement

Mad scientist Mike is building a time machine in his spare time. To finish the work, he needs a resistor with a certain resistance value.

However, all Mike has is lots of identical resistors with unit resistance R0 = 1. Elements with other resistance can be constructed from these resistors. In this problem, we will consider the following as elements:

1. one resistor;
2. an element and one resistor plugged in sequence;
3. an element and one resistor plugged in parallel.

With the consecutive connection the resistance of the new element equals R = Re + R0. With the parallel connection the resistance of the new element equals $$R = \frac{1}{\frac{1}{R_{e}} + \frac{1}{R_{0}}}$$. In this case Re equals the resistance of the element being connected.

Mike needs to assemble an element with a resistance equal to the fraction $${ \frac { a } { b } }$$. Determine the smallest possible number of resistors he needs to make such an element.

## Input

The single input line contains two space-separated integers a and b (1 ≤ a, b ≤ 10^{18}). It is guaranteed that the fraction $${ \frac { a } { b } }$$ is irreducible. It is guaranteed that a solution always exists.

## Output

Print a single number — the answer to the problem.

Please do not use the %lld specifier to read or write 64-bit integers in С++. It is recommended to use the cin, cout streams or the %I64d specifier.


## Note

In the first sample, one resistor is enough.

In the second sample one can connect the resistors in parallel, take the resulting element and connect it to a third resistor consecutively. Then, we get an element with resistance $$\frac{1}{\frac{1}{1}+\frac{1}{1}}+1=\frac{3}{2}$$. We cannot make this element using two resistors.

## Samples

Sample 1 input:
1 1

Sample 1 output:
1

Sample 2 input:
3 2

Sample 2 output:
3

Sample 3 input:
199 200

Sample 3 output:
200

## Teacher feedback

try again
