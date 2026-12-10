P=[]
S=0
n,k=map(int,input().split())
A=list(map(int,input().split()))
for i in range(n):
    if not A[i] in P:
        P.append(A[i])
        S+=1
        if len(P)>k:
            test=0
            for j in range(len(P)):
                if not P[j] in A[i+1:n]:
                    del P[j]
                    test=1
                    break
            if test==0:
                del P[0]
print(S)