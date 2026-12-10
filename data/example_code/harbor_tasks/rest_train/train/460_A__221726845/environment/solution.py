n,m=map(int,input().split())
c=n
while n>m-1:
	n/=m
	c+=n
print(int(c))