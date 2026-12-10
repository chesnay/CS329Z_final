a,b=map(int,input().split());x1=0
for i in (2,3,5):
 while a%i==0 and b%i==0:
    a=a/i;b/=i
 while a%i==0:
     a=a/i
     x1=x1+1
 while b%i==0:
   b=b/i
   x1=x1+1
if a==b:
    print(x1)
else:
    print(-1)