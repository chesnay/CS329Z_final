a = input()
a, b = a[0], a[2]
n = int(input())
s = ['^', '>', 'v', '<', '^']
if n % 2 == 0:
    print('undefined')
else:
    j = 0
    f = 0
    for i in range(5):
        if a == s[i]:
            f = 1
            j = i
        if f and b == s[i]:
            j = i - j
            break
    if n % 4 == j:
        print('cw')
    else:
        print('ccw')