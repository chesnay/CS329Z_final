n,m,c=map(int,input().split())
a=[]
kitten=0
s = 0
for i in range(n):
	q=input()
	for j in range(m):
		a+=[0]
		if q[j] == 'Y':
			a[j]+=1
		if a[j] >= c and a[j]!=-1:
			s+=1
			a[j]=-1
print(s)