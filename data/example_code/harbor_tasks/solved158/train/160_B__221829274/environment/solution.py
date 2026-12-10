n=int(input())
num=input()
num=[int(i) for i in num]
num1=sorted(num[:n])
num2=sorted(num[n:])
min_num=num[0]
max_num=num[0]
out=0
for i in num:
    min_num=min(i,min_num)
    max_num=max(i,max_num)
if min_num in num1 and max_num in num1:
    out=-1
elif min_num in num2 and max_num in num2:
    out=-1
elif min_num in num1 and min_num in num2:
    out=-1
elif max_num in num1 and max_num in num2:
    out=-1
elif min_num in num1:
    i=0
    while(i<n):
        if num1[i]>num2[i]:
            out=-1
            break
        i+=1
elif min_num in num2:
    i=0
    while(i<n):
        if num1[i]<num2[i]:
            out=-1
            break
        i+=1
if out==-1:
    print('NO')
else:
    print('YES')