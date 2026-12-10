n, m = map(int,input().split())
a = list(map(int,input().split()))
z = list(map(int,input().split()))
k = 0
for i in range(m):
    if a.count(i+1) >= z[i]:
        k += 1
if k == m:
    print('YES')
else:
    print('NO')