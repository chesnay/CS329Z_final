x,y=input().split()
x=int(x)
y=int(y)
d=input().split()
even=0
odd=0
c=[]
counter=0
for i in d:
    if d.index(i)!=len(d)-1:
        if int(i)%2==0:even+=1
        if int(i)%2==1:odd+=1

        if even==odd:
            d=d[d.index(i):]
            cost=abs(int(d[d.index(i)])-int(d[d.index(i)+1]))
            if cost<=y:                    
                    c.append(cost)
c.sort()

for i in c:
    if i<=y:
        if y-i>=0:
            y-=i
            counter+=1
    
                
                

print(counter)