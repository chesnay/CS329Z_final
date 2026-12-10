k,a,b=map(int,input().split())
print(-1 if a<k and b%k or b<k and a%k else a//k+b//k)