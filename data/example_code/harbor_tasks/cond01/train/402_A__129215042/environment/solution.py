k,a,d,v=map(int,input().split())
s=0
m = a//(v*k)
a-=m*v*k
d-=m*(k-1)
s+=m
if d:
    s+=1
    a-=(d+1)*v
if a>0 and a%v==0:
    s+=a//v
elif a>0 and a%v!=0:
    s+=a//v+1
print(s)