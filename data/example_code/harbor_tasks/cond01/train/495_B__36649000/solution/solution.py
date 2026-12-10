a,b=map(int,input().split())
r=0
c=1
v=a-b
while c*c<=v:
 if v%c== 0:
  r+=(c>b)+(c*c<v and v>b*c)
 c+=1
print('infinity' if a==b else r)