a, b = map(int, input().split())
s = k = 0
while a != 0:
    s += a
    k += a % b
    a = a // b
    if k >= b:
        k = k // b
        s += k
print(s)