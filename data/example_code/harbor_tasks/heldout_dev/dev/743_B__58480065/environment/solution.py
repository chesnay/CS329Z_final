import math
x=int(input().split()[1])

while True:
    num=math.log(x,2)
    if num ==0 :
        print('1')
        break
    if round(num,3)%int(num)==0 :
        print(int(num)+1)
        break
    x = x - (2 ** int(num))