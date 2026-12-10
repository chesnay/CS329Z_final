l=list(map(int,input().split()))
l.sort()
a=l[0]+l[5]+l[2]
b=l[0]+l[5]+l[3]
c=l[1]+l[4]+l[3]
d=l[1]+l[4]+l[2]
e=l[0]+l[3]+l[4]
f=l[1]+l[2]+l[5]
g=l[0]+l[1]+l[5]
h=l[4]+l[3]+l[2]
if (a==c):
    print("YES")
elif (b==d):
    print("YES")
elif e==f:
    print("YES")
elif g==h:
    print("YES")
else:
    print("NO")