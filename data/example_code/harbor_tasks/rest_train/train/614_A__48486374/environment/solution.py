import math 
l,r,k=map(int,input().split())
p=math.log(l,k)
p1=math.ceil(p)
p2=pow(k,p1)
if(p2>r):
    print(-1)
else:
    while(p2<=r):
        print(p2,end=" ")
        p2=p2*k;