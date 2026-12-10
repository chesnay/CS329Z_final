n = int(input())
s = list(map(int, input().strip().split()))
ch = s[0]
if ch == 0:
    S = False
else:
    S = True
c = 1
cS, cU = [], []
for i in range(1,n):
    if s[i] == ch:
        c += 1
    else:
        if S:
            cS.append(c)
            S = False
        else:
            cU.append(c)
            S = True
        ch = s[i]
        c = 1

if S:
    cS.append(c)
    S = False
else:
    cU.append(c)
    S = True

if len(cS) > len(cU):
    m = sum(cS)
    a = sum(cS)
    for i in range(len(cU)):
        a = a + cU[i] - cS[i]
        m = max(m, a)
elif len(cS) < len(cU):
    m = cU[0] + sum(cS)
    a = cU[0] + sum(cS)
    for i in range(len(cS)):
        a = a + cU[i+1] - cS[i]
        m = max(m, a)
else:
    m = sum(cS)
    a = sum(cS)
    for i in range(len(cS)):
        a = a + cU[i] - cS[i]
        m = max(m, a)
print(m)