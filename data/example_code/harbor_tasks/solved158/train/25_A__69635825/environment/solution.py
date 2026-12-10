n=int(input())
l=list(map(int,input().split()))
m=[]
c=0
for i in range(n):
    if l[i]%2==0:
        m.append(i+1)
        c+=1
if c==1:
    print(m[0])
if c>1:
    for i in range(1,n):
        if i not in m:
            print(i)