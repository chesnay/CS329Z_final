a = []
n = int(input())
for i in range(1,n+1):
	if n % i == 0:
		a += [i]

a1 = 0
a2 = 0

mn = 100000
for i in range(len(a)):
	for j in range(len(a)):
		if a[i] * a[j] == n:
			if abs(a[i]-a[j]) < mn:
				mn = abs(a[i]-a[j])
				a1 = a[i]
				a2 = a[j]

print(a1,a2)