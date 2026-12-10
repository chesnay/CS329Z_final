from math import log2, ceil

n, k = map(int, input().split())

ln = ceil(log2(n + 1))

if k == 1:
    print(n)

else:
    print((2 ** ln) - 1)