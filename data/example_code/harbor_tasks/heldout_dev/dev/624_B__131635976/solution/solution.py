input()
d={}
s=0
for i in map(int,input().split()):
 while i in d and i:i-=1
 d[i]=1
 s+=i
print(s)