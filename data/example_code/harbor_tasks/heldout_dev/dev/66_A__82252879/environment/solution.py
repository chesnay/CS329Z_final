n = int(input())
if n<2**7:
    print("byte")
elif n<2**15:
    print("short")
elif n<2**31:
    print("int")
elif n<2**65:
    print("long")
else:
    print("BigInteger")