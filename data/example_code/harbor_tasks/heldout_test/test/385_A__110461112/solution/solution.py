I=lambda:list(map(int,input().split()))
n,c=I()
a=I()
print(max([a[i]-a[i+1]-c for i in range(n-1)]+[0]))