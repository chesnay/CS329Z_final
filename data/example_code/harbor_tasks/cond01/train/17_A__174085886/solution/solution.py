n,k=map(int, input().split());a=[];q=0
for p in range(2,n+1):
    if all(p%j!=0 for j in a): a.append(p)
for p in range(len(a)-1):
    if a[p]+a[p+1]+1 in a: q+=1
print("YES" if q>=k else "NO")