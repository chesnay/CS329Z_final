n=int(input())
if n%2==0:
    print(n//2)
    s='2 '*(n//2)
    print(s)
else:
    print(1+(n-3)//2)
    k='2'*((n-3)//2)
    print(k,end=' ')
    print(3)