l=[]
c=0
count=0
for a in range(5):
    n=int(input())
    l.append(n)
    if n==1:
        c=1
if c==1:
    print(l[4])
else:
    for i in range(1,l[4]+1):
        if i%l[0]==0 or i%l[1]==0 or i%l[2]==0 or i%l[3]==0:
            count+=1
    print(count)