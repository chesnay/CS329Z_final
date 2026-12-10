n=int(input())
a=*map(int,input().split()),
x,y=sorted([a.index(1),a.index(n)])
print(max(y,n-1-x))