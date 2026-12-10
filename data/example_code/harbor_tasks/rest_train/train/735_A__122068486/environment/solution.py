n,k=map(int,input().split())
a=str(input())
a=list(a)
start=a.index('G')
found=0
end=a.index('T')
if start<end:
    for i in range(start,n,k):
        if a[i]=="#":
            found=0
            break
        else:
            if a[i]=="T":
                found=1
                break
else:
    for i in range(start,-1,-k):
        if a[i]=="#":
            found=0
            break
        else:
            if a[i]=="T":
                found=1
if found==1:
    print("YES")
else:
    print("NO")