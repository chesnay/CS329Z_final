#rOkY
t=int(input())
f=1
m=t
x=t
sum=0
s=""
while(t>0):
    s+=str(f)
    s+=' '
    
    s+=str(m)
    s+=' '
    f+=1
    m-=1
 
    t-=1

print(s[0:x*2])