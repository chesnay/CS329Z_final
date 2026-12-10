s = input()
if "of month" in s:
	if "31" in s:
		print(7)
	elif "30" in s or "29" in s:
		print(11)
	else:
		print(12)
else:
	if int(s[0]) in [1, 2, 3, 4, 7]:
		print(52)
	else:
		print(53)