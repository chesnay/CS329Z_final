from math import gcd

Y, W = map(int, input().split())
p = 6 - max(Y, W) + 1

if Y == W == 1:
    print('1/1')
elif Y == W == 6:
    print('0/1')
else:
    c=p
    p = p // gcd(p, 6)
    d = 6 // gcd(c, 6)
    print(f"{p}/{d}")