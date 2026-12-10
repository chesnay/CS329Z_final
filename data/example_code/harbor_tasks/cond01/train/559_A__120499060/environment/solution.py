import math
a=list(map(int,input().split()))
l=[[0,0],[a[0],0]]
k1=math.pi/3
k=k1
for i in range(1,len(a)-1):
    a1=l[i][0]+math.cos(k)*a[i]
    b1=l[i][1]-math.sin(k)*a[i]
    k=k+k1
    l.append([a1,b1])
area1=abs(((l[0][0]-l[2][0])*(l[1][1]-l[3][1]))-((l[1][0]-l[3][0])*(l[0][1]-l[2][1])))
area2=abs(((l[0][0]-l[4][0])*(l[3][1]-l[5][1]))-((l[3][0]-l[5][0])*(l[0][1]-l[4][1])))
area=area2+area1
noto=area*2
noto=noto/(3**0.5)
noto=int(noto)
print(noto)