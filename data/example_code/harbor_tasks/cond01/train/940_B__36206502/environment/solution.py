n = int(input())
k = int(input())
a = int(input())
b = int(input())
ans = 0
if (k == 1):
    ans = (n - 1) * a
else:
    while(n != 1):
        if (n % k == 0):
            nw = n // k
            len = 1
            while(nw % k == 0):
                nw = nw // k
                len = len + 1
            x = min((n - nw) * a, b * len)
            ans += x
            n = nw
        else:
            ans += (n % k) * a
            n -= n % k
        if (n == 0):
            ans -= a
            n = 1
print(ans)