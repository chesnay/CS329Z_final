a,b,c,d=input(),input(),input(),input()
a=len(a)-2
b=len(b)-2
c=len(c)-2
d=len(d)-2
e=False
if a<=c/2 and a<=b/2 and a<=d/2 or a>=2*c and a>=2*b and a>=2*d: e='A'
if b<=a/2 and b<=c/2 and b<=d/2 or b>=2*a and b>=2*c and b>=2*d:
    if e==False:
        e='B'
    else:
        e='C'
if c<=a/2 and c<=b/2 and c<=d/2 or c>=2*a and c>=2*b and c>=2*d:
    if e==False:
        e='C'
if d<=a/2 and d<=b/2 and d<=c/2 or d>=2*a and d>=2*b and d>=2*c:
    if e==False:
        e='D'
    else:
        e='C'
if e==False: e='C'
print(e)