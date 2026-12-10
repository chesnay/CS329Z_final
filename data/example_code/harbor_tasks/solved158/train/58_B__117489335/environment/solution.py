import math
n=int(input())
if n==1:
    print(1)
elif n==2:
    print('2 1')
elif n==3:
    print('3 1')
elif n==4:
    print('4 2 1')
else:
    l=[]
    i=0
    tem=n
    for j in range(1,int(math.sqrt(n))+1):
        if tem%j==0 and (n//j)%(j)==0:
            if n//j!=j:
                l.insert(i,tem//j)
                tem=tem//j
                l.insert(i+1,j)
                i+=1
            else:
                l.insert(i,tem//j)
                break
        elif tem%j==0 and tem//j>j:
            l.insert(i,tem//j)
            i+=1
    j=0
    while(j<len(l)-1):
        if l[j]<=l[j+1]:
            del l[j]
        elif l[j]%l[j+1]!=0:
            del l[j+1]
        else:
            j+=1
        
    for j in range(len(l)):
        print(l[j],end=" ")