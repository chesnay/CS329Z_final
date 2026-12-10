n,m,mn,mx=map(int,input().split())
p=list(map(int,input().split()))
s=n-m
if mn in p and mx in p:
    print("Correct")
elif max(p)>mx or min(p)<mn:
    print("Incorrect")
elif mn in p:
    if s>=1:
        print("Correct")
elif mx in p:
    if s>=1:
        print("Correct")
elif s>=2:
    print("Correct")
else:
    print("Incorrect")