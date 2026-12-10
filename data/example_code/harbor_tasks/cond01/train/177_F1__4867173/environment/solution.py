n, k, t = map(int, input().split())
p = [0] * k
for i in range(k):
    h, w, r = map(int, input().split())
    p[i] = (r, w, h)
p.sort()
q, g, a, b = [0], 10 ** 10, [0] * (n + 1), [0] * (n + 1) 
def f(i, s):
    global p, q, a, b, k, t, g
    r = [(p[j][1], p[j][2], s + p[j][0]) for j in range(i, k) if a[p[j][1]] == b[p[j][2]] == 0]
    q += [s[2] for s in r]
    i += 1
    if len(q) > t:
        q.sort()
        g = q[t - 1] - 1
    
    for h, w, s in r:
        if s > g: break
        a[h], b[w] = 1, 1
        f(i, s)
        a[h], b[w] = 0, 0
           
f(0, 0)
print(g + 1)