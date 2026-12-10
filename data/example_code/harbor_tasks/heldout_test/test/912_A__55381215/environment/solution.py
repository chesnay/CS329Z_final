a = list(map(int,input().split()))
b = list(map(int,input().split()))
c = 2*b[0] + b[1]
d = b[1] + 3*b[2]
e = c-a[0]
f = d-a[1]
if e<0 and f>0:
 print(f)
elif e>0 and f<0:
 print(e)
elif e<0 and f<0:
 print(0)
else:
 print(e+f)