n,m,a,b=map(int,(input().split()))
x=(n//m)*b
y=(n%m)*a
z=(n%m)*b
w=n*a
v=n*b
q=1e10
if n<m:
    q=b
print(min((x+y),w,(x+z),w,q))