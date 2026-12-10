n, m, a = map(int, input().split())
if(n*m)<(a*a):
    print("1")
elif n%a==0 and m%a==0:
    print(int((n*m)/(a*a)))
elif n%a!=0 and m%a!=0:
    n=int(n/a)
    m=int(m/a)
    print((n*m)+n+m+1)
elif n%a!=0 and m%a==0:
    n=int(n/a)
    m=int(m/a)
    print((n*m)+n)
elif m%a!=0 and n%a==0:
    n=int(n/a)
    m=int(m/a)
    print(int((n*m)+m))