def f(n, c):
    res = 0
    j = len(n) - 1
    step = int(c)
    for i in n:
        d = int(i)
        res += d * (step ** j)
        j -= 1
    return res

def conv(n,radix):
    digits="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    r=""
    while(n>0):
        k=n%radix
        r=digits[k]+r
        n=n//radix
    return r

a, b = input().split()
m = 0
for el in a:
    d = int(el)
    if d > m:
        m = d + 1
for el in b:
    d = int(el)
    if d > m:
        m = d + 1
x = f(a, m)
y = f(b, m)
res = x + y
result = conv(res, m)
print(len(result))