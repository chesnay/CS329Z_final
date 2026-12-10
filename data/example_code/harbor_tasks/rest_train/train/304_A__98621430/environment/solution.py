import math
n = int(input())
ans = 0
for a in range (1, 1001):
	for b in range (a + 1, 1001):
		c = a * a + b * b
		c = math.sqrt(c)
		if (c == math.floor(c) and c <= n):
			ans += 1
print(ans)