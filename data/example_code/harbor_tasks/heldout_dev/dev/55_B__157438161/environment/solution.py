l=input().split()
q,w,e=input().split()
from itertools import permutations
o=10**18
for a,b,c,d in permutations(l):
    o=min(o,eval(str(a+q+b)+e+str(c+w+d)),eval(str(eval(str(eval(a+q+b))+w+c))+e+d))
print(o)