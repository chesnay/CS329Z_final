n = int(input())
a = int(input())
b = int(input())
c = int(input())
z = 1
x = 0
y = 0
s = 0
if n == 1 :
    print(0)
elif a < b and a < c:
    print(a*(n-1))
elif b < c and b < a:
    print(b * (n - 1))
elif c < a and  c < b:
    if b < a:
        print(b + c*(n-2))
    else:
        print(a + c*(n-2))
elif a==b and b==c :
    print((n-1)*a)
'''else:
    while n > 1:
        if  a < b and z == 1:
            s += a
            n -= 1
            x = 1
            z = 0
        elif a > b and z == 1:
            s += b
            n -= 1
            y = 1
            z = 0
        elif a < c and x == 1:
            s += a
            n -= 1
            x = 0
            z = 1
        elif a > c  and x == 1:
            s += c
            n -= 1
            y = 1
            x = 0
        elif b < c and y == 1:
            s += b
            n -= 1
            y = 0
            z = 1
        elif b > c  and y == 1:
            s += c
            n -= 1
            y = 0
            x = 1
    print(s)'''