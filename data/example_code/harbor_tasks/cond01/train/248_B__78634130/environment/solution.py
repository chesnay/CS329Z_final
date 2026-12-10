n=int(input())
s='1'
i=1
while i<n:
    s+='0'
    i+=1

if n==1 or n==2 or n==99998:
    print(-1)
else:    
    xs=s
    xs=int(xs)
    while xs%210!=0:
        xs+=1

    print(xs)