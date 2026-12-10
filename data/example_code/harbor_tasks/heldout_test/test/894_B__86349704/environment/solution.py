def f(no):
    if(no==0):
        return 1
    elif(no%2==1):
        return (2*f(no-1))%1000000007
    else:
        tmp=f(no/2)
        return (tmp*tmp)%1000000007

n,m,k=input().split()
n=int(n)
m=int(m)
k=int(k)
if(n%2!=m%2 and k==-1):
    print(-1)
else:
    print(f((n-1)*(m-1)))