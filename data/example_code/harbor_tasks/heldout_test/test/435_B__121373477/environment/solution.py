s = input().split()
k = int(s[1])
v, t = [], []
for x in s[0]:
    v.append(int(x))
    t.append(int(x))
t.sort(reverse=True)
for i in range(len(t)):
    index = -1
    for j in range(i, len(v)):
        if v[j] == t[i]:
            index = j
            break
    if k >= index - i:
        k -= (index - i)
        for j in range(index, i, -1):
            v[j], v[j - 1] = v[j - 1], v[j]
    else:
        l, r = i, i + k
        while l < r and k > 0:
            m, index = 0, -1
            for j in range(l, r + 1):
                if v[j] > m:
                    m = v[j]
                    index = j
            for j in range(index, l, -1):
                v[j], v[j - 1] = v[j - 1], v[j]
                k -= (v[j] != v[j - 1])
                if k == 0:
                    break
            l += 1
            r = min(len(v) - 1, r + 1)
        break
ans = 0
for x in v:
    ans = ans * 10 + x
print(ans)