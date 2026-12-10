n, m , k = [int(i) for i in input().split()]


def get_min_pillow(bed,x):
    res = (x-1) *x /2
    if bed >x-1:
        res += bed -x + 1
    elif bed <x-1:
        temp =x-1 - bed
        res -= temp * (temp + 1)/2
    return res


def check(x):
    return (get_min_pillow(k-1,x) + x + get_min_pillow(n-k,x)) <= m


l = 1
r = m + 1
ans = 1

while r - l > 1:
    mid = (l + r) >> 1
    if check(mid):
        ans = mid
        l = mid
    else:
        r = mid
print(ans)