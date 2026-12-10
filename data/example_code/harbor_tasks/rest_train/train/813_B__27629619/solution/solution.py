x, y, l, r = map(int, input().split())
a = [0]
for i in range(70):
    for j in range(70):
        a.append(x ** i + y ** j)
a.sort()
ans = 0
for i in range(len(a) - 1):
    ans = max(ans, min(r, a[i + 1] - 1) - max(l, a[i] + 1) + 1)
print(ans)