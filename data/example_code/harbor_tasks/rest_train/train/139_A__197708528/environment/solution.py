n = int(input())
*a, = map(int, input().split())
i = 0
while n > 0:
    n -= a[i]
    i += 1
    if 7 == i and n:
        i = 0
print(i)