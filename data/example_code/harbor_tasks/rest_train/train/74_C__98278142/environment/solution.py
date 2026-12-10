n, m = map(int, input().split())

if n > m:
    n, m = m, n


def go_1(n, m, a):
    x, y = a, 0

    while True:
        # odd
        dx = (n - 1) - x
        if y + dx > (m - 1):
            dy = (m - 1) - y
            return x + dy
        y += dx
        x += dx

        # even
        dx = x - 0
        if y + dx > (m - 1):
            dy = (m - 1) - y
            return x - dy
        y += dx
        x -= dx


def go_2(n, m, a):
    x, y = a, 0

    while True:
        # odd
        dx = x - 0
        if y + dx > (m - 1):
            dy = (m - 1) - y
            return x - dy
        y += dx
        x -= dx

        # even
        dx = (n - 1) - x
        if y + dx > (m - 1):
            dy = (m - 1) - y
            return x + dy
        y += dx
        x += dx


def go(n, m, a):
    result = [
        go_1(n, m, go_1(n, m, a)),
        go_1(n, m, go_2(n, m, a)),
        go_2(n, m, go_1(n, m, a)),
        go_2(n, m, go_2(n, m, a)),
    ]
    return list(set(result))


used = {}
result = 0
for i in range(n):
    if i in used:
        continue
    result += 1
    used[i] = 1
    for ai in go(n, m, i):
        used[ai] = 1
print(result)