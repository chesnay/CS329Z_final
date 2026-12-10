n=int(input())
l=[int(i) for i in input().split()]
a=len(l)
su=0
an=0
while(a==1):
    if(l[0]==1):
        print(0)
        a+=1
    else:
        print(1)
        a+=1
        
if(a>2):
    if(0 not in l ):
        print(len(l)-1)
    else:
        a=l.index(0)
        b=len(l) - l[::-1].index(0) - 1
        for i in range(len(l)):
            if(l[i]):
                su-=1
            else:
                su+=1
            if(su<0):
                su=0
            an=max(an,su)
           
        print(l.count(1)+an)