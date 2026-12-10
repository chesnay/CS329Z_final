a = int(input())
b = int(input())
c = int(input())
v1 = a+b+c
v2 = a*(b+c)
v3 = a*b*c
v4 = (a+b)*c
if v1 > v2 and v1 > v3 and v1 > v4:
    print(v1)
elif v2 > v1 and v2 > v3 and v2 > v4:
    print(v2)
elif v3 > v1 and v3 > v2 and v3 > v4:
    print (v3)
else:
    print (v4)
# a = 2
# b = 1
# l = 3
# N = 4