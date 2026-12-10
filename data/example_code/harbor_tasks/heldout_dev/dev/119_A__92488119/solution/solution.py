import math
*a,n=map(int,input().split())
i=0
while n>=0:
	n-=math.gcd(a[i],n)
	i=1-i
print(i)