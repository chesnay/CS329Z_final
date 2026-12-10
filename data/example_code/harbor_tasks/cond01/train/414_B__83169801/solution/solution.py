def C(n,m):
    a=1
    for i in range(n-m+1,n+1):
        a*=i
    for i in range(1,m+1):
        a//=i
    return a
n,k=map(int,input().split())
a=0
for i in range (1,n+1):
    t=1
    I=i
    for j in range(2,i+1):
        s=0
        while I%j==0:
            s+=1
            I//=j
        if s:
            t*=C(s+k-1,s)
    a+=t
print(a%(10**9+7))