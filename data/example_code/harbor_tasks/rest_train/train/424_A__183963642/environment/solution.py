a=int(input())
b=input()
b=list(b)
c=0
for i in range(a):
    if b[i]=='X':
        c=c+1
d=0
if c==a//2:
    print(0)
    print("".join(b))
elif c>a//2:
    print(c-(a//2))
    d=c-(a//2)
    for i in range(a):
        if b[i]=='X':
            b[i]='x'
            d=d-1
        if d==0:
            break
    print("".join(b))
elif c<a//2:
    print((a//2)-c)
    d=(a//2)-c
    for i in range(a):
        if b[i]=='x':
            b[i]='X'
            d=c-1
        if d==0:
            break
    print("".join(b))