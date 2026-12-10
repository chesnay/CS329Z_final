import sys

def sqr(x):
    return x * x

def tri(x):
    return (x + 1) * x // 2

def solve(t):
    sum_ = t * t + (t + 1) * (t + 1)
    if t > l: sum_ -= sqr(t - l)
    if t > r: sum_ -= sqr(t - r)
    if t > u: sum_ -= sqr(t - u)
    if t > d: sum_ -= sqr(t - d)
    if t > l + d: sum_ += tri(t - (l + d) - 1)
    if t > l + u: sum_ += tri(t - (l + u) - 1)
    if t > r + d: sum_ += tri(t - (r + d) - 1)
    if t > r + u: sum_ += tri(t - (r + u) - 1)
    return sum_ >= c

for line in sys.stdin:
    n, x, y, c = map(int, line.split())
    l, r, u, d = x - 1, n - x, y - 1, n - y
    low, high = 0, 2 * n
    while low <= high:
        mid = (low + high) // 2
        if solve(mid): high = mid - 1
        else: low = mid + 1
    print(low)