a=list(map(int,input().split()))
k=(a[0]//2)+(a[0]%2)
j=1
while k%a[1]!=0 and j!=a[0]:
    if k%a[1]!=0:
        k=k+1
        j=j+1
    else:
        j=j+1
if k%a[1]==0:
    print(k)            
else:
    print(-1)