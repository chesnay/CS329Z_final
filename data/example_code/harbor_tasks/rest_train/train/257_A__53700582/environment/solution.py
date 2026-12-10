n,m,k=map(int,input().split())
a=list(map(int, input().split()))
a.sort(reverse=True)
for i in range(n):
    if k>=m:
        print(i)
        break
    k+=a[i]-1
if k<m:print(-1)