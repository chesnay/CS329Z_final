import math
p,q,r,s=[int(i) for i in input().split()]
g=math.gcd(r,s)
r//=g
s//=g
e=min(p//r,q//s)
print(e*r,e*s)