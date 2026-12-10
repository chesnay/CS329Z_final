l=[]
for i in range(3):
    a,b=list(map(int,input().split()))
    l.append((a,b))
x=(l[0][0]-l[1][1]+l[2][0])/2
y=l[0][0]-x
z=l[1][0]-x
r=l[0][1]-z
l=[x,y,z,r]
s=set(l)
if len(s)!=len(l) or x>9 or y>9 or z>9 or r>9 or x==0 or y==0 or z==0 or r==0  or x !=int(x) or y !=int(y) or z !=int(z) or r!=int(r):
    print(-1)
else:
    print(int(x),int(y))
    print(int(z),int(r))