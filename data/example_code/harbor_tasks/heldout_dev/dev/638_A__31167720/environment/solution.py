n, a = map(int, input().split())
print(a // 2 + 1 if a % 2 else 1 if a == n else a // 2 + n // 2 - 1)