n=int(input())
a=[0]*3
b=[0]*3
for i in range(3):
    a[i],b[i]=map(int,input().split())
if(a[1]+a[2]+b[0]<=n):
    if(n-a[1]-b[0]>b[1]):
        print(b[0],b[1],n-b[0]-b[1])
    else:
        print(b[0],n-a[1]-b[0],a[1])
else:
    print(n-a[1]-a[2],a[1],a[2])