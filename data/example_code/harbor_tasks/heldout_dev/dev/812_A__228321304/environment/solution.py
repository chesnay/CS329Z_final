l1, s1, r1, p1=[int(a)for a in input().split()]
l2, s2, r2, p2=[int(a)for a in input().split()]
l3, s3, r3, p3=[int(a)for a in input().split()]
l4, s4, r4, p4=[int(a)for a in input().split()]
if (l1+s1+r1>0 and p1==1) or (l2+s2+r2>0 and p2==1) or (l3+s3+r3>0 and p3==1) or (l4+s4+r4>0 and p4==1) :
    print("YES")
    exit()
elif p1==1 and l1+s1+r1==0 and l2==0 and s3==0 and r4==0:
    print("NO")
    exit()
elif p2==1 and l2+s2+r2==0 and l3==0 and s4==0 and r1==0:
    print("NO")
    exit()
elif p3==1 and l3+s3+r3==0 and l4==0 and s1==0 and r2==0:
    print("NO")
    exit()
elif p4==1 and l4+s4+r4==0 and l1==0 and s2==0 and r3==0:
    print("NO")
    exit()
if p1==p2==p3==p4==0:
    print("NO")
    exit()
if p1==p2==p3==p4==1 and l1==s1==r1==l2==s2==r2==l3==s3==r3==l4==s4==r4==0:
    print("NO")
    exit()
if  p1==p2==1 and  l1+s1+r1==0 and l2+s2+r2==0 and (r3==1 or l3+s3+r3==0) and (l4==1 or l4+s4+r4==0):
    print("NO")
    exit()
if  p1==p3==1 and  l1+s1+r1==0 and l3+s3+r3==0 and (s2==1 or l2+s2+r2==0) and (s4==1 or l4+s4+r4==0):
    print("NO")
    exit()
if  p1==p4==1 and  l1+s1+r1==0 and l4+s4+r4==0 and (r2==1 or l2+s2+r2==0) and (l3==1 or l3+s3+r3==0):
    print("NO")
    exit()
if  p2==p3==1 and  l3+s3+r3==0 and l2+s2+r2==0 and (r4==1 or l4+s4+r4==0) and (l1==1 or l1+s1+r1==0):
    print("NO")
    exit()
if  p2==p4==1 and  l4+s4+r4==0 and l2+s2+r2==0 and (s3==1 or l3+s3+r3==0) and (s4==1 or l4+s4+r4==0):
    print("NO")
    exit()
if  p3==p4==1 and  l3+s3+r3==0 and l4+s4+r4==0 and (r1==1 or l1+s1+r1==0) and (l2==1 or l2+s2+r2==0):
    print("NO")
    exit()
if p1==p2==p3 and  l1+s1+r1==0 and  l2+s2+r2==0 and l3+s3+r3==0 and l4+s4+r4==0:
    print("NO")
    exit()
if  p1==p2==p4 and  l1+s1+r1==0 and  l2+s2+r2==0 and l3+s3+r3==0 and l4+s4+r4==0:
    print("NO")
    exit()
if p2==p3==p4 and  l1+s1+r1==0 and  l2+s2+r2==0 and l3+s3+r3==0 and l4+s4+r4==0:
    print("NO")
    exit()
else:
    print("YES")
    exit()