#!/usr/bin/env python3

s = input()
ans = -1
for i in range(1, len(s)):
	for j in range(i + 1, len(s)):
		s_ = [s[: i], s[i : j], s[j : ]]
		good = True
		for t in s_:
			if str(int(t)) != t:
				good = False
		for t in s_:
			if int(t) > 10 ** 6:
				good = False
		if good:
			ans = max(ans, sum(map(int, s_)))
print(ans)