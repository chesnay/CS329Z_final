x=int(input())
w=0
i=1
a=[]
while i*i<=x :
    if x%i==0:
        b=i
        test=True
        a.append(i)
        while b!=0 and test :
            k=b%10
            b=b//10
            if str(x).find(str(k))!=-1:
                w=w+1
                test=False
    z=i
    i=i+1
for i in range (len(a)):
    q=x//a[i]
    b=q
    test=True
    while b!=0 and test :
        k=b%10
        b=b//10
        if str(x).find(str(k))!=-1:
            w=w+1
            test=False
if z*z==x:
    print(w-1)
else :
    print(w)