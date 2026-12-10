n=int(input())

l=list(map(int,input()))

l1=sorted(l[:n])

l2=sorted(l[n:])

s=set()

for i in range(n):

    if l1[i]<l2[i]: s|={1}

    elif l1[i]>l2[i]: s|={2}

    else: s|={3}

if sum(s)<3: print("YES")

else: print("NO")