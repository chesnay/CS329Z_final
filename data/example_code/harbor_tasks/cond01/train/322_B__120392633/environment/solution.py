r, g, b = [int(x) for x in input().split()]
x = min(r, g, b)
r1, g1, b1 = r - x, g - x, b - x
t = [r1, g1, b1].count(2) == 2 and [r1, g1, b1].count(0) == 1 and min(r, g, b) > 0
print(x + r1 // 3 + g1 // 3 + b1 // 3 + int(t))