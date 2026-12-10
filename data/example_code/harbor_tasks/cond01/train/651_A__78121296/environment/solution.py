a,b=map(int,input().split())
cnt=0
if a<3 and b<3:
    a,,b=0,0
while a>0 and b>0:
    cnt+=1
    a,b=max(a,b),min(a,b)
    a-=2
    b+=1
print(cnt)