import math
a=list(map(int,input().split()))
b=list(map(int,input().split()))
n=int(input())
x=sum(a)
y=sum(b)
if n<2:
    if x>=1 and y>=1:
        print('NO')
    else:
        print('YES')
else:
    p=math.ceil(x/5)
    q=math.ceil(y/10)
    if n>=(p+q):
        print('YES')
    else:
        print('NO')