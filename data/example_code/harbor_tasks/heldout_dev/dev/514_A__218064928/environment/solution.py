n=int(input())
a=str(n)
r=0
while n:
    d=n%10
    if d>4:
        d=9-d
    r=r*10+d
    n//=10

if not(r%10):
    r+=9
if len(str(r))!=len(a):
    print(int(str(r)[::-1])*10)
else:
    print(int(str(r)[::-1]))