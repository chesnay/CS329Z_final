s = input().split(' ')

p = int(s[0])
q = int(s[1])

s = input()
n = int(s)

s = input().split(' ')

ok = True

for i in range(n):
    x = int(s[i])
    p = p-q*x
    if p<0:
        ok = False
        break;
    t = p
    p = q
    q = t

if ok:
    print("YES")
else:
    print("NO")