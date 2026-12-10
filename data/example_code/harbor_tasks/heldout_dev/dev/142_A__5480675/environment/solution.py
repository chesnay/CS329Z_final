n = int(input())
x = int(sqrt(n))
while n % x: x -= 1
def f(x, y): return (x + 2) * (y + 2) + (2 * (x + y + 2) * n) // (x * y)
print(f(x, n // x), f(1, 1))