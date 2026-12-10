s=['']*4
r='NO'
vars=['xx.','x.x','.xx']
for i in range(4):
    s[i]=input()
    if (s[i][:3] in vars) or (s[i][1:] in vars):
        r='YES'
    if i>1:
        for j in range(4):
            if s[i-2][j]+s[i-1][j]+s[i][j] in vars:
                r='YES'
for i in range(1,3):
    for j in range(1,3):
        if s[i-1][j-1]+s[i][j]+s[i+1][j+1] in vars or s[i-1][j+1]+s[i][j]+s[i+1][j-1] in vars:
            r='YES'
print(r)