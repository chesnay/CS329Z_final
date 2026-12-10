n, k = map(int, input().split())
arr = list(map(int, input().split()))
count = 0
rem = 0

for a in arr:
    if a + rem <= 8:
        k -= a
    else:
        k -= 8
        rem += a - 8

    count += 1
    if k <= 0:
        break

print(-1 if k > 0 else count)