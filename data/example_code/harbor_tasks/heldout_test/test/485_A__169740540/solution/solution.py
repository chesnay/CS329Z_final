a,m=map(int,input().split())
print(["Yes","No"][(a<<17)%m>0])