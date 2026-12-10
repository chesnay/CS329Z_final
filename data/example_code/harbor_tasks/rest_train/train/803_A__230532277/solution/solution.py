n,k=map(int,input().split())
if k>(n*n):
	print(-1)
else:
	mat=[[0]*n for i in range(n)]
	for i in range(n):
		if k==0:
			break
		mat[i][i]=1
		k-=1
		for j in range(i+1,n):
			if k>1:
				mat[i][j]=1
				mat[j][i]=1
				k-=2
#		print(mat,k)
	for i in mat:
		print(*i)