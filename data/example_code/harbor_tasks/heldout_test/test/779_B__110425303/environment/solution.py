n,k=map(str,input().split())
temp=10**int(k)
if int(n)<temp:print(len(n)-1)
else:
	count=0
	i=len(n)-1
	while int(int(n)%temp)!=0:
		if n[i]!='0':
			n = n[:i]+n[i+1:]
			count+=1
		i-=1
	print(count)