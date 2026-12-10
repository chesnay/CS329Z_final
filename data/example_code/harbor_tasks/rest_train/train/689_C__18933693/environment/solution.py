k=int(input())
ans=-1
def calc(n):
    t,ans=2,0
    while t*t*t<=n:
        ans+=n//t//t//t
        t+=1
    return ans

l,r=0,10**9
while l<=r:
    s=(l+r)//2
    t=calc(s)
    if k==t: ans=s; r=s-1
    if k>t: l=s+1
    if k<t: r=s-1
print(ans)