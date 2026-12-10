# LUOGU_RID: 101540472
s = input().replace('5', '2').replace('9', '6')
t = input().replace('5', '2').replace('9', '6')
print(min(t.count(c) // s.count(c) for c in s))