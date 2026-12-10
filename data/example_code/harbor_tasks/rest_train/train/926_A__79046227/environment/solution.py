from math import log
l,r = map(int,input().split())

r1 = int(log(r,3))

s = 3**r1
count = 0
while s >= 1:

	k = s
	while k <= r:
		if k >= l:
			count = count + 1
		k = k*2
	s = int(s/3)
print(count)