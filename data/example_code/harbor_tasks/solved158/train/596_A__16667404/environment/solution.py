n = int(input())
p = []
for i in range(n):
    x, y = map(int, input().split())
    p.append([x, y])

if n == 1:
    print(-1)
elif n == 2:
    if p[0][0] != p[1][0] and p[0][1] != p[1][1]:
        print(abs(p[0][0] - p[1][0]) * abs(p[0][1] - p[1][1]))
    else:
        print(-1)
else:
    w, h = 0, 0
    if p[0][0] != p[1][0]:
        w = abs(p[0][0] - p[1][0])
        h = abs(p[0][1] - p[2][1])
    else:
        w = abs(p[0][0] - p[2][0])
        h = abs(p[0][1] - p[1][1])
    print(w * h)