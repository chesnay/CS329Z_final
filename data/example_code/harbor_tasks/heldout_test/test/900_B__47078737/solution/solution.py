a,b,c=map(int,input().split())
for i in range(2*b):
  a*=10
  if a//b==c:exit(print(i+1))
  a%=b
print(-1)