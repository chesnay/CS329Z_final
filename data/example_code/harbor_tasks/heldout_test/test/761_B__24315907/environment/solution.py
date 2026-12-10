n,l = map(int,input().split())
a1 = map(int,input().split())
a2 = map(int,input().split())
a =[]
b =[]
a11=[]
b11=[]
k = 0

for i in a1:
    k =k+ 1
    if k == 1:
        minus = i
        a.append(0)
    else:
        a.append(i-minus)
a.append(l)
k = 0

for i in a2:
    k =k+ 1
    if k == 1:
        minus = i
        b.append(0)
    else:
        b.append(i-minus)
b.append(l)
for x in range(n):
    a11.append(a[x+1]-a[x])
    b11.append(b[x+1]-b[x])
ai=a11.index(max(a11))
bi=b11.index(max(b11))
s = 'YES'

for i in range(len(b11)):
    if ai == 0:
        ai = len(b11)
    if bi ==0:
        bi = len(b11)
    ai=ai-1
    bi=bi-1
    if a11[ai] !=b11[bi]:
        s = 'NO'
print(s)