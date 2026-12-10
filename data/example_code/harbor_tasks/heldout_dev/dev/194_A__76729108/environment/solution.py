n,k=map(int,input().split())
if(3<=k<=5):
	print(0)
else:
	if((3*n-k)>=0):
		print(3*n-k)
	else:
		print(0)