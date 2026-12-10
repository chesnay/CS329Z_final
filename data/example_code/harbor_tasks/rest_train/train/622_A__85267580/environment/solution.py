from math import sqrt
t = int(input())

n = -(-(-1+sqrt(1+8*t))//2)


print(int((n-(n*(n+1))//2)%t))