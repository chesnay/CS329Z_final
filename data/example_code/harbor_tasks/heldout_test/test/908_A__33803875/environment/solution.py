c1 = 0
c2 = 0
lis = ['a','e','i','o','u']
st = input()
for c in st:
    if c>='0' and c<='9':
        if int(c)%2 :
            c1+=1
    elif c in lis:
        c2+=1
if c2==0:
    print(0)
else:
    print(c1+c2)