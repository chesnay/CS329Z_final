n,k,*L=map(int,input().split()+input().split())
K=[0]*k
for i in range(n):
  if L[i]==1:K[i%k]+=1
X=n//k
print(sum([min(x,X-x)for x in K]))