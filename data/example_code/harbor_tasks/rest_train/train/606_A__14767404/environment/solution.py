import sys
import string

def main():
    a = [int(x) for x in input().split()]
    b = [int(x) for x in input().split()]
    x = 0
    y = 0
    for i in range(0, 3):
        if (a[i] > b[i]):
            d = a[i] - b[i]
            x += (d + 1) // 2
            a[i] = b[i] - d % 2
            y += d % 2
        elif (a[i] < b[i]):
            y += b[i] - a[i]
    if (x == y):
        print("Yes")
    else:
        print("No")

main()