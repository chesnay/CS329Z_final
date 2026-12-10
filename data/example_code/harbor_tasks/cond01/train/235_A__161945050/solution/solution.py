x=int(input())
if x<=2:
    print(x)
elif x%2==0 and x%3==0:
    print((x-1)*(x-2)*(x-3))
elif x%2==0:
    print((x)*(x-1)*(x-3))
else:
    print(x*(x-1)*(x-2))