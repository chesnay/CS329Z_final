a=int(input())
b=int(input())
z=lambda x:int(str(x).replace("0",""))
print(["NO","YES"][z(a)+z(b)==z(a+b)])