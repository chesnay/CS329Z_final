a,b,c,n=map(int,input().split())
m=0
r=a+b-c
if r==n or a<c or b<c or a>n or b>n or c>n:
    print('-1')
else:
    print(n-r)