a, b, f, k = map(int, input().split())
ans = 0
t = b
l = a - f
x = 0
while k > 0:
    if x == 0:
        t -= f
        if t < 0:
            ans = -1
            break
        t -= l
        if k == 1:
            l = 0
        if t + b < 0:
            ans = -1
            break
        if t - l < 0:
            t = b - l
            ans += 1
        k -= 1
        x = a
    else:
        t -= l
        if t < 0:
            ans = -1
            break
        t -= f
        if k == 1:
            f = 0
        if t + b < 0:
            ans = -1
            break
        if t - f < 0:
            t = b - f
            ans += 1
        k -= 1
        x = 0
print(ans)