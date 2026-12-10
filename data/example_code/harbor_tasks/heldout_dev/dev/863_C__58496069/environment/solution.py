x = [[0 for i in range(4)] for j in range(4)]
y = [[0 for i in range(4)] for j in range(4)]
vis = [[0 for i in range(4)] for j in range(4)]
dic = {}

k, a, b = list(map(lambda _: int(_), input().split()))
for i in range(3):
    x[i+1][1], x[i+1][2], x[i+1][3] = list(map(lambda _: int(_), input().split()))
for i in range(3):
    y[i+1][1], y[i+1][2], y[i+1][3] = list(map(lambda _: int(_), input().split()))

s1 = s2 = 0
dic[1] = [s1, s2]
xx = a - b
yy = b - a
if xx == -2 or xx == 1:
    xx = 1
else:
    xx = 0
if yy == -2 or yy == 1:
    yy = 1
else:
    yy = 0
s1 += xx
s2 += yy
vis[a][b] = 1

cnt = 1
a1 = a
b1 = b
while True:
    aa = a1
    bb = b1
    a1 = x[aa][bb]
    b1 = y[aa][bb]

    cnt += 1

    if vis[a1][b1] != 0:
        tmp = vis[a1][b1]
        break

    vis[a1][b1] = cnt
    dic[cnt] = [s1, s2]

    xx = a1 - b1
    yy = b1 - a1
    if xx == -2 or xx == 1:
        xx = 1
    else:
        xx = 0
    if yy == -2 or yy == 1:
        yy = 1
    else:
        yy = 0
    s1 += xx
    s2 += yy


ans1 = s1
ans2 = s2
k -= cnt - 1
s1 -= dic[tmp][0]
s2 -= dic[tmp][1]
cnt -= tmp
ans1 += (k // cnt) * s1
ans2 += (k // cnt) * s2
k %= cnt

while k > 0:
    xx = a1 - b1
    yy = b1 - a1
    if xx == -2 or xx == 1:
        xx = 1
    else:
        xx = 0
    if yy == -2 or yy == 1:
        yy = 1
    else:
        yy = 0
    ans1 += xx
    ans2 += yy

    aa = a1
    bb = b1
    a1 = x[aa][bb]
    b1 = y[aa][bb]
    k -= 1

print(ans1, ans2)