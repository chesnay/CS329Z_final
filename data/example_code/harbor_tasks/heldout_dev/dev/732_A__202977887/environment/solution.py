k,r=input().split()
if k[-1]=="1":
    print(r)
elif k[-1]=="0":
    print(1)
elif k[-1]=="5":
    print(2)
else:
    l=k[-1]
    k=int(k)
    r=int(r)
    for i in range(1,10):
        if (i*k)%10==r or (i*k)%10==0:
            print(i)
            break