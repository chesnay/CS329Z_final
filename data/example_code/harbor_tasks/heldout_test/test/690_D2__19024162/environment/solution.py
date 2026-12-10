n, m = map(int,input().split())
n, m = min(n,m), max(n,m)
f1 = 1
const = 10**6 + 3
for i in range(m+1, n+m+1):
    f1 *= i
    f1 %= const
f2=1
for i in range(1, n+1):
    f2 *= i
    f2 %= const
print((f1//f2 - 1) % const)