x=list(map(int,input().split()))
p=x[1]+x[2]
p=abs(p)
p=p%x[0]
if x[2]<0:
    p=x[0]-p
if p==0:
    p=x[0]
print(p)