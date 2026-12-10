a,c=map(int,input().split())
b=0
i=0
while a+c>0:
    b+=(3+c-a)%3*3**i
    a=a//3
    c=c//3
    i+=1
print(b)