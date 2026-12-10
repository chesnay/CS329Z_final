n,m=map(int,input().split())
x=range(32)
print(sum(a*a+b-n==a+b*b-m==0 for a in x for b in x))