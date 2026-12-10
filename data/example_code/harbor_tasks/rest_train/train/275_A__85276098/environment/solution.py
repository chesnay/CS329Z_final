def change(x):
    if x==0:
        return 1
    else:
        return 0
    
def fn(i,j,x):
        x[i][j]=change(x[i][j])
        if i-1>-1:
            x[i-1][j]=change(x[i-1][j])
        if i+1<3:
            x[i+1][j]=change(x[i+1][j])
        if j-1>-1:
            x[i][j-1]=change(x[i][j-1])
        if j+1<3:
            x[i][j+1]=change(x[i][j+1])
        return x

x=[[1,1,1],[1,1,1],[1,1,1]]
index=[]
for i in range(3):
    a=input().split()
    for j in range(len(a)):
        if int(a[j])%2==1:
            index.append((i,j))

for i in index:
    a=x
    fn(i[0],i[1],a)

for i in a:
    print(*i,sep="")