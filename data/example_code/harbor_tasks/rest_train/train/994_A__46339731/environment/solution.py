n, m = map(int, input().split())
x = [int(i) for i in input().split()]
y = [int(i) for i in input().split()]
r = []
for i in y:
    if i in x:
        r.append(x.index(i))
    else:
        break
r.sort()
print(" ".join(str(x[i]) for i in r))