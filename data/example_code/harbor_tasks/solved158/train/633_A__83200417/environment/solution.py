def func(a,b,c):
    j=0
    while j<c:
        p=(c-(j*a))/b
        if p>=0 and p.is_integer():
            return 1
        j+=1
    return 0

a,b,c=map(int,input().split())
if func(a,b,c):
    print("Yes")
else:
    print("No")