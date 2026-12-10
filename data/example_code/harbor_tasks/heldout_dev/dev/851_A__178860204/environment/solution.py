n,k,t=input().split()
k=int(k)
n=int(n)
t=int(t)
if(t<k):
    print(t)
elif (t>k and t<=n):
    print(k)
else:
    op=n-(t-k)
    print(op)