from math import log2
 
a = input().split(' ');
h = int(a[0])
w = int(a[1])
 
f = 2**int(log2(h))
s = 2**int(log2(w))
 
if f > s :
    f = min(f, int(s*1.25))
else:
    s = min(s, int(f*1.25))
 
ff2 =  min(int(s*1.25), h)
ss2 =  min(int(f*1.25), w)
 
if f*ss2>ss*ff2:
    print(f, ss2)
else:
    print(ff2, s)