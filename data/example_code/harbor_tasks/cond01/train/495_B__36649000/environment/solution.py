import math
a,b=map(int,input().split())
k=0
if a==b:
    print('infinity')
elif b>a:
    print(0)
else:
    for i in range(1,math.ceil((a-b)**.5)+1):
        if (a-b)%i==0 and i>b:
            k+=1
        if (a-b)//i>b and (a-b)%i==0 and i!=(a-b)**.5:
            k+=1
    print(k)