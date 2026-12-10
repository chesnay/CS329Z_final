import math
h, w = map(int, input().split())
a = 1
while (a << 1 <= h and a << 1 <= w):
    a <<= 1
n = min(h, round(a * 5 / 4))
m = min(w, round(a * 5 / 4))
if n >= m:
    print(n, a)
else:
    print(a, m)