def f(x, y):
    if y<=2:
        return (x**y)%(10**9+7)
    elif y%2==0:
        return (f(x, y//2)**2)%(10**9+7)
    else:
        return (x*f(x, y//2)**2)%(10**9+7)

n=int(input())
#z=n*(1+2**n)//2
print(((1+f(2, n))*f(2, n-1))%(10**9+7))