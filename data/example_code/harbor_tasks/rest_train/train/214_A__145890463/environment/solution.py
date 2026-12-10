n,m = map(int,input().split())
a= int((n)**0.5)
b=n-a**2
# print(a,b)
x=int((m)**0.5)
y=m-x**2
# print(x,y)

if ((a**2+b==n and b**2 +a==m) or (x**2+y==m and x+y**2==n)) and n!=m:
    print(1)
elif ((a**2+b==n and b**2 +a==m) or (x**2+y==m and x+y**2==n)) and n==m:
    print(2)
else:
    print(0)