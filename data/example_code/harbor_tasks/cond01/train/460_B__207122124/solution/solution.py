a,b,c=list(map(int,input().split()))
k=[]
for i in range(1,82):
    x=b*(i)**a+c
    if 0<x<10**9 and sum(map(int,str(x)))==i:
        k.append(x)
print(len(k))
print(*k)