import math
n,k,l,m = map(int,input().split())
k=k*l
m=m*n
a=abs(k-m)
b=max(k,m)
x=math.gcd(a,b)
a//=x
b//=x
print(a,"/",b,sep="")