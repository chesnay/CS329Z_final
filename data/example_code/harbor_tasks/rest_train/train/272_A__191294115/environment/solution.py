n = int(input()) + 1
a = (sum(map(int, input().split(" ")))-1) % n
b = 5

if(n-a >= 5):
    print(5)
else:
    first = n - (a+1)
    second = (n-1)*((b-first)//n)
    third = (b-first)%n
    if(third > 0):
        print(first + second + third - 1)
    else:
        print(first + second)
#
# if(a == n-1):
#     print(5-5//n)
# else:
#     print(a-5//n)