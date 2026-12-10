a,b,n=map(int,input().split())
# a=1 
# b=3 
# n=3
f = [1]*(n+1)
mod = 10**9+7
for i in range(1, n+1):
    f[i] = f[i-1]*i%mod
 
v = [a, b]

def OK(x):
    while x > 0:
        if x%10 not in v:
            return False
        x =x// 10
    return True

ans = 0
for i in range(n+1):
    if OK(a*i+(n-i)*b)==True:
        ans = (ans+ pow(f[i]*f[n-i], mod-2, mod) )%mod
print(f[n]*ans%mod)