from math import log10

k,b,n,t = map(int,input().split())
if k !=1 :
    result = log10(( t*(k-1)+b)//(k-1+b)) // log10(k)
    r = int(n-result)
    print(max(r,0))
else :
    c=((k**n)*1+ (b*n))
    cnt=0;d=t
    while (True):
        if (d >= c): break;
        d = d * k + b
        cnt += 1
    print(cnt)