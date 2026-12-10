s = input()
l = len(s)
d = 0
for i in range(l-1):
    if s[i] == s[i+1]:
        d += 1
print(25*l+26-d)