s = input()
l = len(s)
i = int(l / 2)
p = True
d = True
for j in range(i):
    if s[j] != s[l - 1 - j]: p = False
    if s[j] != s[j+i]: d = False
if p and not d: print(l - 1)
elif not p and not d: print(l)
else: print(0)