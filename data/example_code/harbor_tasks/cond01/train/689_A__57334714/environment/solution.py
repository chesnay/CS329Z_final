_, l, r = input(), list(map(int, (input()))), 1
for t in (4, 0, 0, 0, 1, 1, 1, 2, 1, 2), (1, 0, 1, 2, 0, 1, 2, 0, 1, 2):
    x = sorted(map(t.__getitem__, l))
    r *= x[-1] - x[0]
print(('NO', 'YES')[r in (4, 8)])