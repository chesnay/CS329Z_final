def f(s, i):
	ss = int(s)
	x = int(ss**0.5+0.5)
	if x*x == ss and x > 0:
		return 0
	r = 1000
	if i == 0:
		if 1 < len(s) and s[1] != '0':
			r = min(r, 1 + f(s[1:],0))
		i += 1
	for j in range(i,len(s)-(1 if len(s) == 1 else 0)):
		r = min(r, 1 + f(s[:j]+s[j+1:], j))
	return r

n = input()
r = f(n,0)
if r >= 1000:
	print(-1)
else:
	print(r)