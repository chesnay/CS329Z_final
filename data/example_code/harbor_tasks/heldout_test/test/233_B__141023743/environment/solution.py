flag=False
import math
n=int(input())
x1=0
for i in range(1,91):
    x1=(math.sqrt(pow(i,2)+4*n)-i)/2
    total=0
    if int(x1)==x1:
        for j in str(int(x1)):
            total=total+int(j)
        if total==i:
            flag=True
            break
if flag==True:
    print(int(x1))
else:
    print(-1)