s,x1,x2 = map(int,input().split())
t1,t2 = map(int,input().split())
p,d = map(int,input().split())
paidal = abs(x2 - x1) * t2
if(t2 <= t1):
    print(paidal)
else:
    ans = 0
    busAayi = 0
    if(x1 >= p):
        if(d == 1):
            ans += abs(x1 - p) * t1
        else:
            ans += abs(2*p + abs(p - x1)) * t1
            d = 1
    else:
        if(d == 1):
            ans += abs(2*(s - p) + abs(p - x1)) * t1
            d = -1
        else:
            ans += abs(x1 - p) * t1
    if(x2 >= x1):
        if(d == 1):
            ans += (x2 - x1) * t1
        else:
            ans += abs(2*x1 + abs(x1 - x2))  * t1
    else:
        if(d == 1):
            ans += abs(2 * (s - x1) + abs(x1 - x2)) * t1
        else:
            ans += abs(x2 - x1) * t1
    print(min(paidal, ans))