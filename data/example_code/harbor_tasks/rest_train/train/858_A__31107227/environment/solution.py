from math import gcd
n, k = map(int, input().split())
l = list(map(int, str(n)))
if l.count(0) >= k:
    print(n)
else:
    print(n * 10 ** k // gcd(n, 10 ** k))