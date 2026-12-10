m, b = map(int, input().split())
print(max((x + y) * (x + 1) * (y + 1) for y, x in enumerate(range(b * m, -m, -m))) // 2)