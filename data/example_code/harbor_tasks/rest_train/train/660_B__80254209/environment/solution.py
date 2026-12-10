n,m=map(int,input().split())
ls=[]
if m>2*n:
    for i in range(2*n+1,m+1,2):
        ls.append(i)
        ls.append(i-2*n)
        j=i+1
        if j<=m:
            ls.append(j)
        ls.append(j-2*n)
else :
    for i in range(1,m+1,1):
        ls.append(i)
print(*ls)