n,d=map(int,input().split())
s=input()
c=0
f=1
i=0
while(i<n):
	for j in range(d,0,-1):

		if(i+j<n and s[i+j]=="1"):
			c+=1
			i=i+j
			break
	else:
		f=0
		break
if(c==0):
	print(-1)
else:
	print(c)