n = input()
n = int(n[2])
l = list(map(int,input().split()))
s=0
l.sort()
l = l[:n]
for i in l:
    if i<0:
        s+=i
print(-s)