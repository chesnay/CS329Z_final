h1,h2=map(int,input().split())
a,b=map(int,input().split())

if b>=a and h2-h1>8*a:
        print(-1)
else:
    if h2-h1<=8*a:
        print(0)
    else:
        ans=20
        h1+=8*a
        h1=h1-12*b
        f=False
        while(h2>h1):
            if f==False:
                for i in range(1,13):
                    if (h2>h1):
                        h1+=a
                        ans+=1
                    else:
                        f=True
                        break
            if f==False:
                for i in range(1,13):
                    if (h2>h1):
                        h1-=b
                        ans+=1
                    else:
                        f=True
                        break
        print(ans//24)