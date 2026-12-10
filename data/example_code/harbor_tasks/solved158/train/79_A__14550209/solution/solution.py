# LUOGU_RID: 104833348
n, m = map(int, input().split())
for x, y in ((2, 24), (3, 14), (4, 4), (1, 32)):
    t = min(n // x, m // y)
    n -= x * t
    m -= y * t
m -= m // 44 * 44
print(m >= 2 and 10 * n + m >= 22 and 'Ciel' or 'Hanako')