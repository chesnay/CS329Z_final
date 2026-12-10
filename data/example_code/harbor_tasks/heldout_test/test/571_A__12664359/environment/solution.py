def f(n):
	if n % 2 == 0:
		return (n // 2) * ((n // 2) + 1)
	else:
		return (n // 2) * ((n // 2) + 1) + (n // 2) + 1

a, b, c, l = map(int, input().split())
if b > c:
	b, c = c, b
ans = 0
for da in range (0, l + 1):
	a += da
	l -= da
	min_b = max(b, c - a - 1, a - c - 1)
	min_c = max(c, b - a - 1, a - b - 1)
	max_b_plus_c = b + c + l
	if (min_b + min_c > max_b_plus_c):
		continue
	ans += ((max_b_plus_c - min_b - min_c + 1) * (max_b_plus_c - min_b - min_c + 2)) // 2
	if max_b_plus_c - 2 * min_b >= a:
		if a + min_b <= max_b_plus_c - min_b:
			if a + min_b > min_c:
				ans -= f(max_b_plus_c - 2 * min_b - a + 1)
			else:
				ans -= ((max_b_plus_c - min_b - min_c + 1) * (max_b_plus_c - min_b - min_c + 2)) // 2
				if min_c - a < max_b_plus_c - min_c:
					ans += f(max_b_plus_c - 2 * min_c + a)
	if max_b_plus_c - 2 * min_c >= a:
		if a + min_c <= max_b_plus_c - min_c:
			if a + min_c > min_b:
				ans -= f(max_b_plus_c - 2 * min_c - a + 1)
			else:
				ans -= ((max_b_plus_c - min_b - min_c + 1) * (max_b_plus_c - min_b - min_c + 2)) // 2
				if min_b - a < max_b_plus_c - min_c:
					ans += f(max_b_plus_c - 2 * min_b + a)
	if min_b + min_c <= a:
		ans -= ((min(a, max_b_plus_c) - min_b - min_c + 1) * (min(a, max_b_plus_c) - min_b - min_c + 2)) // 2
	l += da
	a -= da
print(ans)