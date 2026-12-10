n,s=map(int,input().split())
t=s
while 1:
 su=sum([int(x) for x in str(t)])
 if t-su<s:
  t+=1
 else:break
 
print(n-t+1 if n>=t else 0)