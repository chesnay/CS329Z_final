i=lambda:map(int,input().split())
n,m=i()
n+=1
a=[n]*n
for x in i():
  if x<n:
    a[x:n]=[x]*(n-x)
    n=x
print(*a[1:])