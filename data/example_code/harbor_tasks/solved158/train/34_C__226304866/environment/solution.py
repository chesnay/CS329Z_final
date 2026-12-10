s=set(map(int,input().split(',')))
l=[i for i in s]
l.sort();n=len(l)
ans=str(l[0])
for i in range(1,n-1):
  if l[i-1]!=l[i]-1:ans+=','+str(l[i])
  elif l[i+1]!=l[i]+1:ans+='-'+str(l[i])
if l[-2]!=l[-1]-1:ans+=','+str(l[-1])
else:ans+='-'+str(l[-1])
print(ans)