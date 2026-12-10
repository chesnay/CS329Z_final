n,m=map(int,input().split())
print([(n-n//2)+(-(n-n//2))%m,-1][n<m])