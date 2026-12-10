# LUOGU_RID: 101542042
c = 0
s = '8(['
for a, b in zip(input()[::2], input()[::2]):
    k = s.index(a)
    if b == s[k - 1]:
        c += 1
    elif b != s[k]:
        c -= 1
print(c and f'TEAM {1 if c > 0 else 2} WINS' or 'TIE')