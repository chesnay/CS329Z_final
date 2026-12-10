*m, = map(int, input().split())
*p, = map(int, input().split())
a, s = map(int, input().split())
ans = 100 * a - 50 * s
for i in range(5):
    ans += max((i + 1) * 500 * 0.3, (1 - m[i] / 250) * (i + 1) * 500 - p[i] * 50)
print(int(ans))