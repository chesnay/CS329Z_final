n=int(input())
n=str(n)
x=int(0)
if(n.count('8')>=1 and n[len(n)-1]!='8'):
    print(1)
else:
    while(1):
        x+=1
        n=str(int(n)+1)
        if('8' in n):
            break
    print(x)