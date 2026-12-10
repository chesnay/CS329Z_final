n,m,z=map(int,input().split())
k=n*m
while(m):
 n,m=m,n%m
print(z*n//k)