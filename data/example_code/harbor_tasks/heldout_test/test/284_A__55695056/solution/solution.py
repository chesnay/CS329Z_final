import math
p=int(input())
ans=1
for x in range(3,p-1):
    if math.gcd(x,p-1)==1: ans+=1
print(ans)