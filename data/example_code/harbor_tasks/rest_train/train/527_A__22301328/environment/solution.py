l = input().split()
a = int(l[0])
b = int(l[1])

count = 0
while a != 0:
	if a < b:
		a, b = b, a
	count += a / b
	a %= b
print(int(count))