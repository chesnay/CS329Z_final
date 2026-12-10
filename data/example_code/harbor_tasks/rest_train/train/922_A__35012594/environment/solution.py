x,y=map(int,input().split())

if y <= 0:
    print('NO')
elif y == 1:
    if x == 0:
        print('YES')
    else:
        print('NO')
elif y == 2:
    if x == 1:
        print('YES')
    else:
        print('NO')
else:
    y -= 2
    x -= 1
    x -= y

    if x < 0:
        print('NO')
    else:
        if x % 2 == 0:
            print('YES')
        else:
            print('NO')