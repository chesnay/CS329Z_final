a,b,k=list(map(int,input().split(' ')))
PRIMES=[]
# M=10**6+1
M=b+1
f=[1]*M
j=-1
for i in range(2,M):
    if f[i]==1:
        PRIMES.append(i)
        if j==-1 and i>=a:
            j=len(PRIMES)-1
    for p in PRIMES:
        if i*p>=M: break
        f[i*p]=0
        if i%p==0: break
li=PRIMES[j:]
n=len(li)
# print(PRIMES)
# print(li)
if n<k:
    print(-1)
else:
    ans=li[k-1]-a+1
    for t in range(k,n):
        ans=max(ans,li[t]-li[t-k])
    ans=max(b-li[-k]+1,ans)
    print(ans)