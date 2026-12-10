x,y = map(int, input(). strip(). split())
xpos = 1+(abs(x)-1)*4
xneg = xpos+2
ypos = 2 +(abs(y)-1)*4
yneg = ypos+2

if x==0:
    if y<0:
        print(yneg)
    elif y>0:
        print(ypos)
    elif y==0:
        print(0)
elif x==1:
    if y<0:
        print(yneg)
    if y>1:
        print(ypos)
    if y ==1:
        print(1)
    if y==0:
        print(0)
elif x>=2:
    if y in range(-1*x+2,x+1):
        print(xpos)
    if y<-1*x +2:
        print(yneg)
    if y>x:
        print(ypos)
elif x==-1:
    if y>=1:
        print(ypos)
    if y==0:
        print(3)
    if y==-1:
        print(3)
    if y<-1:
        print(yneg)
elif x<=-2:
    if y in range(-1*x,abs(x)):
        print(xneg)
    if y>=abs(x):
        print(ypos)
    if y<x:
        print(yneg)