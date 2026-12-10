m = 10**9+7
n=int(input())
d=pow(2,n,m)
d1 = d*(d+1)//2
print(d1 % m)