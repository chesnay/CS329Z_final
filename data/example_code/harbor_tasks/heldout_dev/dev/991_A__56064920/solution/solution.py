a,b,c,n=map(int,input().split())
n-=a+b-c
print((-1,n)[a>=c<=b and n>0])