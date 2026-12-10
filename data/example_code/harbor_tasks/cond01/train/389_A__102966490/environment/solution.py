import math
x=int(input())
a=list(map(int,input().split()))
mina=100
for i in range(x):
    for j in range(x):
        mina=min(mina,math.gcd(a[i],a[j]))
print(mina*x)