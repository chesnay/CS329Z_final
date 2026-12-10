n=int(input())
sum=0
x=[int(x) for x in input().split()]
x.sort()
for i in range (len(x)-1):
    if(x[i+1]-x[i]!=2):
        temp=x[i+1]
        x[i+1]=x[i]+2
        sum+=abs(temp-x[i+1])
print(sum)