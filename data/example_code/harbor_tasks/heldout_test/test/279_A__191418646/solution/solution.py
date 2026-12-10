x,y = map(int,input().split())
if x==y==0:
    print (0)
elif y>x and x >= -y:
    print (y*4-2)
elif y>=x and x<-y:
        print (-1-4*x)
elif y<x and x<=-y+1:
    print(-y*4)
else:
    print(x*4-3)