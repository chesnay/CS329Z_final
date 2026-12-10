n, p, k = map(int, input().split())
if (int(p) == 1 and (int(n) >= int(k))):
    print("(1)", end=" ")
    for i in range(p + 1, p + 1 + k):
        print(i, end=" ")
    if (p + 1 + k <= n):
        print(">>")
elif (int(p) == 1 and n < k):
    print("(1)", end=" ")
    for i in range(p + 1, p + 1 + k):
        print(i, end=" ")

elif (p == n and (n - k) > 0):
    print("<<", end=" ")
    for i in range(n - k, n):
        print(i, end=" ")
    print("("+str(n)+")", end=" ")
elif (p == n and (n - k) <= 0):
    for i in range(1, n):
        print(i, end=" ")
    print("("+str(n)+")", end=" ")
else:
    if (p - k <= 1):
        for i in range(1, p):
            print(i, end=" ")
    elif (p - k > 1):
        print("<<", end=" ")
        for i in range(p - k, p):
            print(i, end=" ")
    print("("+str(p)+")", end=" ")
    if (p + k < n):
        for i in range(p + 1, p + k + 1):
            print(i, end=" ")
        print(">>")
    else:
        for i in range(p + 1, n + 1):
            print(i, end=" ")