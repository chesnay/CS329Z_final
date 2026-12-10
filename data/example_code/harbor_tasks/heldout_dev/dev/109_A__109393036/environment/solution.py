n = int(input())
s = [1, 2, 5, 6, 9, 13]

if n in s:
    print(-1)
elif n % 7 == 0:
    print('7'*(n//7))
elif n % 7 == 4:
    print('4'+'7'*(n//7))
elif n % 7 == 1:
    print('44' + '7' * (n // 7 - 1))
elif n % 7 == 5:
    print('444' + '7' * (n // 7 - 1))
elif n % 7 == 2:
    print('4444' + '7' * (n // 7 - 2))
elif n % 7 == 6:
    print('44444' + '7' * (n // 7 - 2))
else:
    print(-1)