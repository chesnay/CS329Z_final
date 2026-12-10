a,b,m,r=map(int,input().split())
l,s=[],set()
while r not in s:
    s.add(r)
    l.append(r)
    r=(a*r + b)%m
print(len(l)-l.index(r))