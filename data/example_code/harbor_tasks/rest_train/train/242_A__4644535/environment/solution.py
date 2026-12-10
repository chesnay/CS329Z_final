def g(n):
    k = (n - a + 1)
    return ((n + a) * k) // 2 - b * k
    
x, y, a, b = map(int, input().split())
a = max(a, b + 1)

if y > x - 2: print(g(x))
else: print((x - y - 1) * (y - b + 1) + g(y + 1)) 
for i in range(a, x + 1):
    for j in range(b, min(i, y + 1)):
        print(i, j)