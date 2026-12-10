a, x, y = map(int,input().split())
if -a/2 < x< a/2 and 0 < y < a:
    print(1)
elif -a/2 < x < a/2 and a < y < 2*a:
    print(2)
elif -a < x < 0 and 2*a < y < 3*a:
    print(3)
elif 0 < x < -a and 2*a < y < 3*a:
    print(4)
elif -a/2 < x < a/2 and 3*a < y < 4*a:
    print(5)
elif -a < x < 0 and 4*a < y < 5*a:
    print(6)
elif 0 < x < -a and 4*a < y < 5*a:
    print(7)
else:
    print(-1)