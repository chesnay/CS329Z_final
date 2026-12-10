n = 0 
one = 0 
seven = 0
i = 0 
j = 0
    
n = int(input())
if n == 3:
    print('7')
    exit()
if n % 2 == 0: 
    for i in range(1, n // 2 + 1):
        print('1', end="")
else:
    while n > 5:
        print('1', end="")
        n = n - 2
    print('71', end="")