n = int(input())
a = list(map(int, input().split()))
rest = 0

if a[0] == 0:
    rest = 1
elif a[0] == 3 and n > 1:
    j = 1
    while a[j] == 3 and j < n-1:
        j += 1
    if a[j] == 3 or a[j] == 0:
        a[0] = 1
    elif j % 2 == 0:
        if a[j] == 1:
            a[0] = 1
        else:
            a[0] = 2
    else:
        if a[j] == 1:
            a[0] = 2
        else:
            a[0] = 1
for i in range(1, n):
    if a[i] == 0:
        rest += 1
    elif a[i] == a[i - 1]:
        a[i] = 0
        rest += 1
    elif a[i] == 3:
        if a[i - 1] == 1:
            a[i] = 2
        elif a[i - 1] == 2:
            a[i] = 1
        elif i < n-1:
            j = i + 1
            while a[j] == 3 and j < n-1:
                j += 1
            if a[j] == 3 or a[j] == 0:
                a[0] = 1
            elif (j - i) % 2 == 0:
                if a[j] == 1:
                    a[i] = 1
                else:
                    a[i] = 2
            else:
                if a[j] == 1:
                    a[i] = 2
                else:
                    a[i] = 1
print(rest)