from math import factorial
def good(a,b,n):
   blanck=[]
   for first in range(0,n+1):
       s=a*first +b*(n-first)
       if str(s).count(str(a))+str(s).count(str(b))==len(str(s)):
           blanck.append([first,n-first])
   cnt=0
   for i in blanck:
       cnt+=(factorial(n)//((factorial(i[0]))*factorial(i[1])))%(10**9+7)
   return cnt




a,b,c=map(int,input().strip().split())
print(good(a,b,c))