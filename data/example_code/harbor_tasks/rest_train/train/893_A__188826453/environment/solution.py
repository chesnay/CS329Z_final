import sys
L=[]
b=int(input())
for i in range(b):
    c=int(input())
    L.append(c)
A=1
B=1
C=0
if L[0]==1:
    A=1
    B=0
    C=1
else:
    A=0
    B=1
    C=1
for i in range(1,b):
    if L[i]==1 and A==0:
        print("NO")
        sys.exit()
    elif L[i]==2 and B==0:
        print("NO")
        sys.exit()
    elif L[i]==3 and C==0:
        print("NO")
        sys.exit()
    if L[i]==1 and B==0:
        B=1
        C=0
    elif L[i]==1 and C==0:
        C=1
        B=0
    if L[i]==2 and A==0:
        A=1
        C=0
    elif L[i]==2 and C==0:
        C=1
        A=0
    if L[i]==3 and A==0:
        A=1
        B=0
    elif L[i]==3 and B==0:
        B=1
        A=0
print("YES")