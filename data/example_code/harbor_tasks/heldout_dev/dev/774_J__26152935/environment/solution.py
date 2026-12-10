n, k = list(map(int, input().strip().split()))
s = input().strip()

maxq = 0
q = 0
for i in range(n):
    q+=1
    if (s[i] != 'N'):
        q = 0
    maxq = max(maxq, q)

can = False
for i in range(0, n - k):
    if (i == 0 or s[i - 1] != 'N') and (i + k == n or s[i + k] != 'N'):
        a = True
        for j in range(i, i + k):
            a = a and (s[i] != 'Y')
        if (a):
            can = True
            

if (can and maxq <= k):
    print("YES")
else:
    print("NO")