x,y,a,b=map(int,input().split())
 
A=1
while A%x or A%y:
    A+=1
print(b//A-(a-1)//A)