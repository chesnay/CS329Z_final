rnks=["6", "7", "8", "9", "T", "J", "Q", "K", "A"]
cur=input()
v1,v2=input().split()
t1=v1[1]==cur
t2=v2[1]==cur
if(t1+t2==1):
    print("YES" if t1 else "NO")
else:
    print("YES" if rnks.index(v1[0])>rnks.index(v2[0]) else "NO")