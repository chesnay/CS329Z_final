l= input().split('+')
if sorted(l)==l:
	print(sum([int(i) for i in l]))
else:
	print('+'.join(sorted(l[::-1])))