from math import gcd
n,a,b,p,q=map(int,input().split())
print(n//a*p+n//b*q-n//(a*b//gcd(a,b))*min(p,q))