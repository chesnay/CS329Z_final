def cal ( x):
    res = 1
    for i in range(1, x + 1):
        res *= i
    return res

n, m, t = map(int, input().split())
ans = 0
for i in range(4, t):
    a = cal(n)/cal(i)/cal(n - i)
    b = cal(m)/cal(t - i)/cal(m - t + i)
    ans += a*b
print(int(ans))