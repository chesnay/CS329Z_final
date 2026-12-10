I=input
n=int(I())-1
a=int(I())
b=int(I())
c=int(I())
print(max(min(a*n,b*n,c*(n-1)+(min(a,b))),0))