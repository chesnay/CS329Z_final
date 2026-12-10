_,k=map(int,input().split())
r,c=0,0
for x in map(int,input().split()):
  r+=1
  c+=x
  d=min(c,8)
  c-=d;k-=d
  if k<1:break
print([r,-1][k>0])