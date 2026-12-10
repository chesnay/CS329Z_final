n = int(input())


# x = 1378**n 
# print(x % 10)
if n % 4 == 0 and n % 3 != 0 :
    print(6)
elif n == 0 :
    print(1)  
elif n % 2 == 0 :
    print(4)
elif n % 3 == 0 or  n % 7 == 0  :
    print(2)
else : 
    print(8)