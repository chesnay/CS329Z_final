from math import *
k=int(input(''))
l=int(input(''))
if(l%k==0):
    temp=log(l)/log(k)
#     print(temp)
    b=round(temp,2)
#     print(b)
#     print(pow(k,temp))
    if(pow(k,b)==l):
        print('YES',end='\n')
        print(int(b)-1)
    else:
        print('NO')
else:
    print('NO')