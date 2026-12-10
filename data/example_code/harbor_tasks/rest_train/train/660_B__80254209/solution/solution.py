m,n=map(int,input().split())
r=[]
x=2*m
for i in range(1,x+1):
  if i+2*m<=n:r+=[i+x]
  if i<=n:r+=[i]
print(*r)