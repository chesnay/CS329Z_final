n = int(input())
ans = n - (n // 2 + n // 3 - n // 6 + n // 5 - n // 10 - n // 15 + n // 7)
print(ans)