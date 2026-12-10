from functools import lru_cache
_n = input()
a = list(map(int, input().split()))


@lru_cache(maxsize=None)
def solve(m, c, i):
    if m < 0:
        return (-1, False)
    if m == 0:
        return (c, True)
    if i >= len(a):
        return (-1, False)
    r1, ok1 = solve(m - a[i], c + 1, i + 1)
    r2, ok2 = solve(m, c, i + 1)
    if ok1:
        if ok2:
            return (min(r1, r2), True)
        else:
            return (r1, True)
    else:
        if ok2:
            return (r2, True)
        else:
            return (-1, False)


s = sum(a)
for m in range(s // 2 + 1, s + 1):
    mi, ok = solve(m, 0, 0)
    if ok:
        print(mi)
        break
else:
    print(len(s))