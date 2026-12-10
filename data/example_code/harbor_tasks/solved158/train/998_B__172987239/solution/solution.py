from itertools import*
R=lambda:map(int,input().split())
n,b=R()
a=[*R()]
c=[0,0]
r=[]
for x,y in zip(a,a[1:]):
 c[x%2]+=1
 if c[0]==c[1]:r+=[abs(x-y)]
r.sort()
print(next((i for i,x in enumerate(accumulate(r))if x>b),len(r)))