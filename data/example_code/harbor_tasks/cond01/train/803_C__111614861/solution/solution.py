n,k=map(int,input().split())
d=1
div=[]
while (d*d)<=n:
	if n%d==0:
		div.append(d)
		if (d*d)!=n:
			div.append(n//d)
	d+=1
div.sort()
ans=None
s=(k*(k+1))//2
for d in div:
	if n//d >=s:
		ans=d
	else:
		break
if ans:
	for i in range(1,k):
		print(i*ans,end=" ")
		n-=i*ans
	print(n)
else:
	print(-1)