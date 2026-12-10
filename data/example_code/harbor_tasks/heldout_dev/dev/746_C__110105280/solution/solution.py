f = lambda: map(int, input().split())
s, x, y = f()
a, b = f()
p, d = f()
if x > y: d, p, x, y = -d, s - p, s - x, s - y
print(min((y - x) * b, [2 * s * (p > x) + y - p, y + p][d < 0] * a))