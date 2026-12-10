n, m, k = list(map(int, input().split()))

def cnt_lower(x, n, m):
    i, j = x // n, x // m

    cnt = i * n + j * m
    while i < min(j, m):
        i += 1
        cnt += x // i
    while j < min(i, n):
        j += 1
        cnt += x // j
    while (i+1)*(j+1) <= x:
        i += 1
        j += 1
        cnt += 2 * (x // i)
    return cnt - i*j

low = 1
high = n*m
while low < high:
    mid = (low + high) // 2
    c = cnt_lower(mid, n, m)
    if c < k:
        low = mid+1
    elif c > k:
        high = mid
    else:
        low = mid
        high = mid

print(high)