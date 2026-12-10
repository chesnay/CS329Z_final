n , m = map(int,input().split())

la = []
y = m
while True:

    if y % 2 == 0:
        la.append(y // 2)
        y = int(y / 2)

    elif (y - 1) % 10 == 0:
        la.append((y - 1) // 10)  
        y = int((y -1) / 10) 
    else:
        break    
    if y < n:
        break

if n not in la:
    print('NO')
else:
    la.pop()
    la = sorted(la)
    print('YES')
    print(len(la) + 1)
    for i in la:
        print(i,end = ' ')    
    print(m)