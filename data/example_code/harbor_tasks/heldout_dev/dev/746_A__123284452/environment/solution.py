a = int(input())
b = int(input())
c = int(input())
if a < 1 or b < 2 or c < 4:
    print("0")
elif (a < b//2) and a < (c//4):
    print(7*a)
elif ((b//2) < a) and ((b//2) < c//4):
    print((b//2)*7)
else:
    print((c//4)*7)