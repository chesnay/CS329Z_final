n,a=map(int,input().split())
print([n-a,a][a&1]//2+1)