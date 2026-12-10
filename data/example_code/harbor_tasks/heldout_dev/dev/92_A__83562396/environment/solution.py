n, m = map(int,input().split()); p = m//n; q = 0
for j in range(p):
    if q>0:break
    for i in range(1,n+1):
        if m-i>=0: m = m-i
        else: q+=1
print(m)