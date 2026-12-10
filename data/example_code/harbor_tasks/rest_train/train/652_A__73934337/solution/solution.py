# LUOGU_RID: 101607479
x, y, a, b = map(int, open(0).read().split())
t = y - x - 8 * a - 1
print(0 if t < 0 else t // (12 * (a - b)) + 1 if a > b else -1)