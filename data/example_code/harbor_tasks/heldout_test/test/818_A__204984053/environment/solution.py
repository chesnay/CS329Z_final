n, k = map(int, input().split())

if k == 1:
    x = n // 2
    kx = x
else:
    x = n // (2*k + 2)
    kx = k*x

not_winners = n - (x + kx)

print(x, kx, not_winners)