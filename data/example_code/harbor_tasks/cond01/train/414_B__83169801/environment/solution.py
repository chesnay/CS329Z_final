from math import factorial
n,k=(map(int,input().rstrip().split()))
ans=0
ans=factorial(n)//(factorial(k)*factorial(n-k))+factorial(k)
if k==1:
    print(n)
else:
    print(ans)