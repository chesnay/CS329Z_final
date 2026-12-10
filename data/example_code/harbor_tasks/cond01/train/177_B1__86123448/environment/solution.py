n = int(input())
c = n-1
while c > 1:
    s = 0
    for i in range(2, n + 1):
        if n % i == 0:
            c += (n // i)
            n = n // i
            s = 1
            break
    if s == 0:
        c += 1
        break
print(c)