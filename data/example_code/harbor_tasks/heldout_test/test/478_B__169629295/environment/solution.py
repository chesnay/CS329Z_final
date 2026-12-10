from math import comb
n,m=map(int,input().split())
if n==1:
    print(0)
else:
    b=n//m
    c=n%m
    r=comb(b,2)
    e=comb(b+1,2)
    print(e*c+(m-c)*r,end=" ")
    a=n-m+1
    print(comb(a,2))