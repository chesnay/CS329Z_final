a,b=map(int,input().split())
i=1
c=1
while i<=max(a,b):
    if c==1:
        a=a-i
        c=0
    else:
        b=b-i
        c=1
    i+=1
if c==0:
    print('Valera')
else:
    print('Vladik')