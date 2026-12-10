n,t,k,d=map(int,input().split())
print(['No','Yes'][(d//t+1)*k<n])