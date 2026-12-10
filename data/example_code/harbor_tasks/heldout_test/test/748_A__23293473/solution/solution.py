n,m,k=map(int,input().split())
d=m*2;k-=1
print(k//d+1,k%d//2+1,'LR'[k%d%2])