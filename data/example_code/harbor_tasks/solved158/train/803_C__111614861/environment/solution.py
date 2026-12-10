import os
import sys
import math

n, k = map(int, input().split())
if k == 1:
    print(n)
else:
    j = int(math.sqrt(n))
    maxi = int(-1)
    smax = int(-1)
    d = int(n / int(k * (k+1) / 2))
    if d == 0:
        print(-1)
    else:
        r = 1
        for x in range(1, j+1):
            if n % x != 0:
                continue
            if x <= d & x > r:
                r = x
            if int(n / x) <= d & int(n / x) > r:
                r = n / x
        for x in range(1, k):
            print(int(r*x), end=" ")
        n -= int(r * k * (k-1) / 2)
        print(n)