k,b,n,t=map(int,input().split())
z=1
res=n
for i in range(n):
  z=(k*z)+b
  if z<=t:
    res-=1
  else:
    break
print(res)