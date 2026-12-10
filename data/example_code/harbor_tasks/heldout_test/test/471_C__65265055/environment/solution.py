import math
n = int(input())
x = int(math.sqrt(1+24*n))//6
print((x+n%3)//3 )