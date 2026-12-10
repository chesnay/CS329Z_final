n, m, k = map(int, input().split())

s=input()
ans=True
l2=input()

if s[3]=='h':
    dr=0
else:
    dr=1
for i in range(len(l2)):
    if l2[i]=='1':
        if k==n or k==0:
            dr=dr+1%2
        if dr==0:
            k-=1
        else:
            k+=1
        if dr==1:
            if k!=1:
                m=1
            else:
                m=n

        elif dr==0:
            if k!=m:
                m=n
            else:
                m=1
    

    if dr==0 and m<k:
        if m>1:
            m-=1
    if dr==0 and m>k:
        if m<n:
            m+=1
    if dr==1 and m<k:
        if m>1:
            m-=1
    if dr==1 and m>k:
        if m<n:
            m+=1
            
    if m==k:
        ans=False
        break
    
    if k==n or k==0:
            dr=dr+1%2
    if dr==0:
        k-=1
    else:
        k+=1
            
    if m==k:
        ans=False
        time=i
        break
if ans==False:
    print("Controller {0}".format(i+1))
else:
    print("Stowaway")