from decimal import *
getcontext().prec = 1000
a,b,c=input().split()
a=int(a)
b=int(b)
m=str(format(Decimal(a) / Decimal(b),'.1000f'))
m=m[:-1]
# print(len(m))
if c in m:
    l=m.find(".")
    print(m.find(c,l)-l)
else:
    print(-1)