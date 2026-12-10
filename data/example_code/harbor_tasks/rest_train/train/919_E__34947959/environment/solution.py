a=int(input())
b=int(input())
p=int(input("enter a number"))
x=int(input())
s=0
for i in range(1,x+1):
    k=(a*a**i)%p
    if k==b:
        s+=1
print(s)