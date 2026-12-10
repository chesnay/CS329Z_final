r,c=map(int,input().split())
maxi=max(r,c)
cl=[0]*c
count=0
for i in range(r):
    a=input()
    if "S" not in a:
        count+=1
    for j in range(c):
        if a[j]=="S":
            cl[j]=1
ans=0
ans+=maxi*count
for i in cl:
    if not i:
        ans+=r-count
print(ans)