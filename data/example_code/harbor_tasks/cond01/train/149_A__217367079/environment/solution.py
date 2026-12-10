k=int(input())
a=sorted(list(map(int,input().split())))[::-1]

for i in range(12):
    if sum(a[:i]) >= k:
        print(i)
        exit(0)
print(-1)