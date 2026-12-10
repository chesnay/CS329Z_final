import math
a=[int(i) for i in input()]
diff=math.fabs(a[0]+a[1]+a[2]-a[3]-a[4]-a[5])
ans=0
b=sorted([max(i,9-i) for i in a])

while diff>0:
    diff-=b.pop()
    ans+=1
print(ans)