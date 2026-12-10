n = int(input())
ans = (n * (n-1) * (n-2) * (n-3) * (n-4) * (n-5) * (n-6)) / 5040
ans += (n * (n-1) * (n-2) * (n-3) * (n-4) * (n-5)) / 720
ans += (n * (n-1) * (n-2) * (n-3) * (n-4)) / 120
print(int(ans))