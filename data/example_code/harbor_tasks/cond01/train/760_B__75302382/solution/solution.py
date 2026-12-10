n,m,k=map(int,input().split())
m-=n
l,u,x=k,k,1
while m>0 and (u<n or l>1):
    x+=1
    m-=(u-l+1)
    if l>1: l-=1
    if u<n: u+=1
print(x+(m//n))