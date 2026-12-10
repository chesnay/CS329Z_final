colors, friends = map(int, input().split())
s = list(input())
q = []
k = []
flag = 0
for i in s:
    if i not in q:
        t = s.count(i)
        k.append(t)
        q.append(i)
        ind = s.index(i)
        s.pop(ind)
for i in range(len(k)):
    if k[i] > friends:
        flag = 1
        break
print('YES' if flag == 0 else 'NO')