n,k=map(int,input().split())
if n==1:print(0)
else:
    s=n*(n-1)/2-(n-2*k)*(n-2*k-1)/2
    print(int(s))