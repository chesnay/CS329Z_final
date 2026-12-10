def dfs(a: list, b: list):
    global ans
    if len(a) == 0 or len(b) == 0:
        return
    else:
        if (a[0], b[0]) in m:
            ans = 0
            return
        else:
            m.add((a[0], b[0]))
        if b[0] > a[0]:
            ans +=1
            b.append(a[0])
            b.append(b[0])
            a.remove(a[0])
            b.remove(b[0])
            dfs(a, b)
        else:
            ans += 1
            a.append(b[0])
            a.append(a[0])
            b.remove(b[0])
            a.remove(a[0])
            dfs(a, b)


n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
a = a[1:]
b = b[1:]
m = set()
ans = 0
dfs(a, b)
k = 2 if len(a) == 0 else 1
if ans:
    print(ans, k)
else:
    print(-1)