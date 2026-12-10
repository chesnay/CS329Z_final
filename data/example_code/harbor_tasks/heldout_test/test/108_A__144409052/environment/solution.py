h,m=input().split(':')
a=int(h)
b=int(m)
p=a
q=b
if(int(h[::-1])<=60 and int(h[::-1])>b):
    print(h+':'+h[::-1])
else:
    while(1):
        a+=1
        a=a%24
        h=''
        if(a<10):
            h+='0'
        h+=str(a)
        if(int(h[::-1])<=60):
            print(h+':'+h[::-1])
            break