a = list(input())
b = list(input())
c = int("".join(a))+int("".join(b))
d = list(str(c))
for i in a:
    if i == "0":
        a.remove("0")
for j in b:
    if j == "0":
        b.remove("0")
for m in d:
    if m == "0":
        d.remove("0")

C = int("".join(a))+int("".join(b))

if int("".join(d)) == C:
    print("YES")
else:
    print("NO")