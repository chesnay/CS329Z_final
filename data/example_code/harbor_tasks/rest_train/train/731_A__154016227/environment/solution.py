z=input()
i=97
h=[]
k=[]
while i<=122:
    if i>=97 and i<=109:
        h.append(chr(i))
        i=i+1
    else:
        k.append(chr(i))
        i=i+1
q=h+k
r=k+h
e="a"
s=0
for i in z:
    if i=="n" or e=="n":
            s = s + ((q.index(e) - q.index(i)) ** 2) ** .5
            e = i
    else:
        s=s+((r.index(e)-r.index(i))**2)**.5
        e=i
print(int(s))