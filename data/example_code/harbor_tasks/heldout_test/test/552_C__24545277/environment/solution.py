a,b=map(int,input().split())
l=[]
x=1
c=0
while b!=0:
    c=b%a
    b=b//a
    l.append(c)   #nulti indeks najmanja potencija
l.append(0)
l.append(0)
l.append(0)
br=0
t=0
for x in l:
    if x!=0 and x!=1:
        if x==a-1:
            l[br]=-1
            l[br+1]+=1
        else:
            t+=1
            break   
    br+=1
if t==0:
    print("YES")
else:
    print("NO")