a,b=map(int,input().split())
x=y=z=0
for i in range(1,7):
    temp=abs(a-i)-abs(b-i);x+=temp<0;y+=temp==0;z+=temp>0
print(x,y,z)