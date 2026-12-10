a1, b1, c1 = [int(x) for x in input().split()]
a2, b2, c2 = [int(x) for x in input().split()]

det = (a1*b2) - (a2*b1)

if det!=0:
    print(1)
elif ((a1*b2)==(b1*a2) and (a1*c2)==(a2*c1) and (b1*c2)==(b2*c1)) and not (a1==0 and b1==0 and a2==0 and b2==0 and c1!=c2):
    print(-1)
else:
    print(0)