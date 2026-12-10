n=int(input())
x=int(input())
if(x==1):
    if(n%2==0):
        n-=1
        x=2
    else:
        x=0
        n-=1
if(x==0):
    if n%6==1 or n%6==2:
        print("1")
    elif n%6==3 or n%6==4:
        print("2")
    else:
        print("0")

elif(x==2):
    if n%6==4 or n%6==5:
        print("1")
    elif n%6==1 or n%6==6:
        print("2")
    else:
        print("0")