n=int(input())
res=1
while((res*(res+1)//2)<=n):res+=1
ns=[[] for _ in range(res+1)]
cur=1
for i in range(1,res+1):
    for j in range(i+1,res+1):
        ns[i].append(cur)
        ns[j].append(cur)
        cur+=1
print(res)
for e in ns[1:]:
    print(*e)