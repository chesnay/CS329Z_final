n,x,y,p,q=map(int,input().split())
d=abs(x-p)+abs(y-q)

if(abs(x-p)==n):
    d=min(n+y+q,3*n-(y+q))
if(abs(y-q)==n):
    d=min(n+x+p,3*n-(x+p))
print(d)