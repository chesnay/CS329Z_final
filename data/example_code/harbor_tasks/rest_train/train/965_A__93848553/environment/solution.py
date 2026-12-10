from math import ceil
s=input().split()
k,n,s,p=int(s[0]),int(s[1]),int(s[2]),int(s[3])
x=n/s
y=x/p
z=ceil(x)
u=(y*z)/x
print(ceil(u*k))