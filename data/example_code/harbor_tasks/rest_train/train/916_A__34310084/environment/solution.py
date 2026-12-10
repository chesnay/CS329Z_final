x= int(input())

h, m = map(int,input().split())

if "7" in str(h) + str(m):
    print(0)
else:
    time  = h*60 + m
    count = 0
    loop = 0
    while True:
        time -= x
        count += 1
        if "7" in str(time//60) + str(time%60):
            break

        if time <=0 and x<2:
            time = 1440 - time
            loop += 1

        elif loop>2:
            break

    print(count)