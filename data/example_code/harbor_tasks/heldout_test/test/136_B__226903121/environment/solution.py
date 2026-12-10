a, c = map(int, input().split())

def tor(a, b):
    res = 0
    base = 1
    while a > 0 or b > 0:
        res += ((a % 3) + (b % 3)) % 3 * base
        a //= 3
        b //= 3
        base *= 3
    return res

b = 0
while True:
    if tor(a, b) == c:
        break
    b += 1

print(b)