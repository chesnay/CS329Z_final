from math import sqrt

m, n, k = map(int, input().split())
if n < m:
    n, m = m, n
left, right = 1, k + 1
while left + 1 < right:
    mid = (left + right) // 2
    t = mid - 1
    v = min(int(sqrt(t)), m)
    tn, tm = (t - 1) // m, t // n
    ccc = [t // i for i in range(tm + 1, v + 1)]
    if t // n * (n + m) + sum(ccc) * 2 + max(min((tn - tm), len(ccc)) * m, 0) - v * v - sum(
            ccc[:max(min(tn - tm, len(ccc)), 0)]) < k:
        left = mid
    else:
        right = mid
        
print(left)