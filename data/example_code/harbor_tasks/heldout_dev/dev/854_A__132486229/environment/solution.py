n = int(input())
for i in range(1, (n // 2 + 1)):
    x = -(-n // 2) - i
    y = n - x
    if any([x % w == 0 and y % w == 0 for w in range(2, x)]):
        continue
    else:
        print(x, y)
        break