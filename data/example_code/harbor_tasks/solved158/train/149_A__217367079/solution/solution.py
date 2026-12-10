k=int(input())
a=sorted([*map(int,input().split())])
i=11
while k>0 and i>-1:
    k-=a[i]
    i-=1
print([11-i,-1][k>0])