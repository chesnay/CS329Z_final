t=int(input())
c1=0
c2=0
while(t):
    m,c=map(int,input().split())
    if(m>c):c1+=1
    else: c2+=1
    t-=1
if c1>c2:print("Mishka")
elif c1<c2:print("Chris")
else:print("Friendship is magic!^^")