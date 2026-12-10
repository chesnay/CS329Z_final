n=int(input())
str1=input()
sf=0
fs=0
if n==2:
    if str1[0]=='S' and str1[1]=='F':
        print('YES')

else:
    for i in range(0,n-1):
        if str1[i]=='S' and str1[i+1]=='F':
            sf+=1
        if str1[i]=='F' and str1[i+1]=='S':
            fs+=1
    if sf>fs:
        print('YES')
    else:
        print('NO')