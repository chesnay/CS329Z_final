n, b, p = map(int, input().split(' '))
aux = n*p
opt = 2*b+1
if n == 1:
    print(0, p)
res = 0
while(n > 1):
    res += int(n/2)*opt
    n -= int(n/2)
print(res, aux)