a, b = map(int, input().split())
m = (a + b) // 2
q = 1 - (a + b) % 2
res = m - q, q, 6 - m
if a < b:
    print(res[0], res[1], res[2])
else:
    print(res[2], res[1], res[0])