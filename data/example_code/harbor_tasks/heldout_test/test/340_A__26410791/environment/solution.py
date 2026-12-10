'''input
2 3 6 18
'''
from math import gcd
x, y, a, b = map(int, input().split())
l = x * y // gcd(x, y)
if a % l == 0 or b % l == 0:
	print(b//l - a//l + 1)
else:
	print(b//l - a//l)