a, b = map(int, input().split())
if a == b:
    print(1)
elif b - a == 1:
    print(str(b)[-1])
elif b - a == 2 and (b % 5 == 2 or b % 5 == 4):
    print(2)
elif b - a == 3 and b % 5 == 3:
    print(6)
elif (b - a == 3 or b - a == 4) and b % 5 == 4:
    print(4)
else:
    print(0)