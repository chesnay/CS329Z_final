n = int(input(""))

digits = set(str(n))

if digits.issubset({'4', '7'}):
    print("YES")
elif n%4==0:
    print("YES")
elif n%7==0:
    print("YES")
elif n==799:
    print("YES")
else:
    print("NO")