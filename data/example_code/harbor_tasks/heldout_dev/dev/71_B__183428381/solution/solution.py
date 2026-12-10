n, k, t = map(int,input().split())
x = n * k * t / 100

for i in range(n):
    t = min(x, k)
    print(int(t), end = ' ')
    x -= t