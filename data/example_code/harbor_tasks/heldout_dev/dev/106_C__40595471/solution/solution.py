n,m,c,d=map(int,input().split())
ar=[0]*1005
for i in range(c,n+1):
    ar[i]=ar[i-c]+d
for i in range(m):
    a,b,c,d=map(int,input().split())
    for j in range(a//b):
        e=n
        while(e>=c):
            ar[e]=max(ar[e],ar[e-c]+d)
            e-=1
print(ar[n])