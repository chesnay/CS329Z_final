n, m, z = map(int, input().split())
n, m = min(n, m), max(n, m)
if m%n==0:
	print(z//m)
elif m%n!=0 and (m*n)%4!=0:
	print(z//(m*n))
else:
	print(int(z//(m*n/2)))