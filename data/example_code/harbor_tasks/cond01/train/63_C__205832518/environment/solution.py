n = int(input())
ans = []
a = []
for i in range(n):
	aa, b, k = map(int, input().split())
	a.append((aa, b, k))

for i in range(10000):
	s1 = str(i)
	while len(s1) != 4:
		s1 = '0' + s1
	if len(set(s1)) != 4:
		continue
	can = True
	for j in a:
		curb = 0
		curk = 0
		s2 = str(j[0])
		while len(s2) != 4:
			s2 = '0' + s2
		for t in range(4):
			if s1[t] == s2[t]:
				curb += 1
			elif s1[t] in s2:
				curk += 1
		if curb != j[1] or curk != j[2]:
			can = False
	if can:
		ans.append(i)
if len(ans) == 0:
	print("Incorrect data")
elif len(ans) == 1:
	print(ans[0])
else:
	print("Need more data")