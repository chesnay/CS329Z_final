s=input()
n=len(s)
l1=[]
l2=[]
c=0
for i in range(n):
    if(s[i]=='Q'):
        l1.append(i)
        c+=1
if(c<3):
    print('0')
else:
    c1=0
    for i in range(l1[0]+1,n):
        if(i>l1[c-1]):
            break
        else:
            if(s[i]=='A'):
                l2.append(i)
                c1+=1
    count=0
    for i in range(c):
        for z in range(i+1,c):
            for j in range(c1):
                if(l1[i]<l2[j]):
                    if(l1[i]<l2[j]<l1[z]):
                        count+=1
                    else:
                        break
    print(count)