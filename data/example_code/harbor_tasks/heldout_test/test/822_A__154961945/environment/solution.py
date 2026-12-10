def fact(m):
    return m*fact(m-1)
    
n=input()
l=n.split(" ")
l=[int(x) for x in l]
res=1
if(l[0]>l[1]):
    for i in range(1,l[0]+1):
        res*=i
        if(i==l[1]):
            break
elif(l[1]>l[0]):
    for i in range(1,l[1]+1):
        res*=i
        if(i==l[0]):
            break
elif(l[0]==l[1]):
    res=l[0]
else:
    res=1

print(res)