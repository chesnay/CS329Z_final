n,m,k=map(int,input().split())
lst=list(map(int,input().split()))
m-=1;d1=m-1;d2=m+1;
con1=-100;con2=100
for i in range(d1,-1,-1):
	if lst[i]<=k and lst[i]!=0:
		con1=i
		break
for i in range(d2,n):
	if lst[i]<=k and lst[i]!=0:
		con2=i
		break
con1=m-con1;con2-=m
#print(con1,con2,m)
print(10*(con1 if con1<con2 else con2))