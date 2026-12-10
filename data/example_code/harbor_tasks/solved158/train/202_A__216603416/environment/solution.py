s=input()
l=list(a)
l.sort()
s=""
for i in range(n):
    if l[i]==l[-1]:
        u +=l[i]
return u