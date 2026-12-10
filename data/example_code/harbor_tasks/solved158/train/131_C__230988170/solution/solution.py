from math import comb
c = 0
n, m, t = map(int, input().split())
for i in range(4, t):
    c += comb(n, i)*comb(m, t-i)
print(c)