import math

n, l, r = map(int, input().split())
ls = list(map(int, list(bin(n)[2:])))
rs = 0
for i in range(l, r + 1):
    rs += ls[int(math.log2(i & -i))]
print(rs)