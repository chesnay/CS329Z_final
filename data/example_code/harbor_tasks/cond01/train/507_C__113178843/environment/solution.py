S=input().split()
h=int(S[0]);n=int(S[1])-1
ans=0;di=0
while h>0:
    h=h-1
    if (((n>>h)&1)^di)!=0 :
        ans=2**(h+1)+ans
    else :
        ans=ans+1;di=1
print(ans)