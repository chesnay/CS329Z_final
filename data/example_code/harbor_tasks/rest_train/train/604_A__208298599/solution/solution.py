cin = lambda:map(int,input().split())
x=500
sum=0

for i,j in zip(cin(),cin()):
    sum+= max(0.3*x,(1-i/250)*x - 50*j)
    x+=500
s,u=cin()
print(int(sum+100*s-50*u))