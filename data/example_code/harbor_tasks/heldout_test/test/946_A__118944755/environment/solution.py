n=int(input())
a=sorted(list(map(int,input().split())))
c,d=0,0
for i in range(len(a)):
    if a[i]>=0:
        c=c+1
        j=i
    else:
        d=d+1
if c==n or d==n:
    print(abs(sum(a)))
else:
    print(sum(a[j:])-sum(a[:j]))