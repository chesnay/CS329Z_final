from math import *
n=int(input())
n-=1
ans=0
lg=int(log(n,2))+1
for i in range(lg):
    x=n-pow(2,i)
    x//=(2*(i+1);
    x+=1
    ans+=(x*pow(2,i))
print(ans)