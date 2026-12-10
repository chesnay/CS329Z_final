def compute(n):
    s=0
    while(n>0):
        s+=n%10
        n=n//10
    return s==10
import sys
input=sys.stdin.readline
n=int(input())
fin=19
while(n>1):
    if(compute(fin)):
        n-=1
    fin+=9
print(fin)