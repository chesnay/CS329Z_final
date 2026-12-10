n=int(input())
li=list(map(int,input().split()))
a=[]
i=0
ans=0
while(i<n):
	if(li[i] in a):
		ans+=1
		a=[]
		a.append(li[i])
		i+=1
	else:
		a.append(li[i])
		i+=1
print(ans+1)