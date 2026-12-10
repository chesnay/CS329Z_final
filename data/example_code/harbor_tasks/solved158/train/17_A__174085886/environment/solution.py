s=str(input()).split(' ')
prim=[]
p=[]
t=[]
z=0
def primer(t):
    l=[]
    for i in range(3,t):
        if(t%i==0):
            l.append(i)
        if(len(l)!=0):
            return False     
    return True

n=int(s[0])
k=int(s[1])
if(k==0):
    print("YES")
    exit()
for num in range(2,n):
    if(primer(num)==True):
        prim.append(num)

prim.remove(4)
i=1
while(i<len(prim)-1):
    z=prim[i-1]+prim[i]+1
    if(z<=n and primer(z)==True):
        t.append(z)
    i=i+1
    if(len(t)>=k):
        print("YES")
        exit()
print("NO")