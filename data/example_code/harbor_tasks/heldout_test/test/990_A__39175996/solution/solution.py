n,m,a,b=map(int,input().split())
print(min(a*(m-n%m),n%m*b))