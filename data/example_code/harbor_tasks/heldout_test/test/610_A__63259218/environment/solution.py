n = int(input())
# print(n//4 - 1 if n%4==0 else n//4)
if n%4==0:
    print(n//4 - 1)
else:
    if n%4==1:
        print(0)
    else:
        print(n//4)