n = int(input())
for i in range(15, -1, -1):
    if n >= 2 ** i:
        n -= 2 ** i
        print(i + 1, end = ' ')