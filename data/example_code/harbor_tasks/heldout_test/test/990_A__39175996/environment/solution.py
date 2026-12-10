n, m, a, b = map(int, input().split())
if n%m==0: print(0)
elif m>n: print(min((m-n)*b, n*b))
else: print(min(n%m*b, (((n-n%m)+m)-n)*a))