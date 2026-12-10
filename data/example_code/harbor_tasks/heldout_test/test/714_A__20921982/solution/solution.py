a,b,c,d,k=map(int,input().split())
a=max(a,c)
b=min(b,d)
print(max(0,b-a+1-(a<=k<=b)))