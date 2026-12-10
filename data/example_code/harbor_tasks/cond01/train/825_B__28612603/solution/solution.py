import sys
from math import *

def minp():
	return sys.stdin.readline().strip()

def mint():
	return int(minp())

def mints():
	return map(int, minp().split())

a = [ minp() for i in range(10) ]
d = [(1,0), (1,1), (0,1), (1, -1)]
for x in range(10):
	for y in range(10):
		for dx, dy in d:
			c1 = 0
			c2 = 0
			for j in range(5):
				xx = x+dx*j
				yy = y+dy*j
				if xx < 10 and yy < 10 and yy >= 0:
					w = a[x+dx*j][y+dy*j]
					if w == 'X':
						c1 += 1
					elif w == '.':
						c2 += 1
			if c1 == 4 and c2 == 1:
				print("YES")
				exit(0)
print("NO")