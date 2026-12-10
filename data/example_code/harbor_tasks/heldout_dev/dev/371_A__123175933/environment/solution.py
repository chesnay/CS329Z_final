#wrong ans 
n,k=map(int,input().split())
l=list(map(int,input().split()))
l2=[]
for i in range(0,n+1-k,k):
	l2.append(l[i:i+k])
ll=[]
# print(len(l2))
# print(l2)
for i in range(len(l2)):
	c=0
	for j in range(len(l2)):
		
		for g in range(k):
			if l2[j][g]!=l2[i][g]:
				c+=1
		# print(l2[i],l2[j],c)
	ll.append(c)
	# print(ll)
ll.extend([l.count(1),l.count(2)])
print(min(ll))