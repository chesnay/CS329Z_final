n,d = map(int,input().split())
s = input()

if "0"*d in s:
	print(-1)
else:
	c=0
	i=0
	while i<n-1:
		if s[i]=="1":
			i+=d
			c+=1
		else:
			i-=1
	print(c)