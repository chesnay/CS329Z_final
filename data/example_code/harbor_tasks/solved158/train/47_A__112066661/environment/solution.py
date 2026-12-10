n=int(input())
b=0
for i in range(30):
    a=(i*(i+1))//2
    if(n==a):
        b=1
        break
if(b==1):
    print('YES')
else:
    print('NO')