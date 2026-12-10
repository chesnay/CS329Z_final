n,m=map(int,input().split())
A=list(map(int,input().split()))
A.insert(0,0)
B=[0]*(n+1)
for i in range(m):
    for j in range(A[i],n+1):
        if B[j]==0:
            B[j]=A[i]
if B[1]==0:
    print("1",end=" ")
    for i in range(2,n+1):
        print(B[i],end=" ")
else:
    for i in range (1, n + 1):
        print (B[i], end=" ")