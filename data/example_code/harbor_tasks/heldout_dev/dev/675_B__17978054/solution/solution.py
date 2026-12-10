n,a,b,c,d=map(int,input().split())
sum = [a+b,a+c,b+d,c+d]
print(n*max(0,n-max(sum)+min(sum)))