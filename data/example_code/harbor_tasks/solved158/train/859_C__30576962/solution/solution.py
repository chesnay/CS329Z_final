input();a=b=0
for i,x in enumerate(list(map(int,input().split()))[::-1]):
    if b>a+x:a+=x
    else:a,b=b,a+x
print(a,b)