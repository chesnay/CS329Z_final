w=input()
c=0
q=w[0]
for i in range(1,len(w)):
    if c>6:
        break
    if w[i]==q:
        c+=1
    else:
        q=w[i]
        c=1
if c>6:
    print('YES')
else:
    print('NO')