a,b=map(int,input().split());x=0
while b>a:b=[b//2,b+1][b%2];x+=1
print(x+a-b)