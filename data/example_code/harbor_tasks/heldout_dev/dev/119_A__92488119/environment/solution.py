def gcd(x, y):
	k=1
	for i in range(1,max(x,y)):
		if x%i==0 and y%i==0:
			k=i
	return k

a, b, n=map(int, input().split(" "))
j=0
g=True
while g:
	if j%2==0:
		if n>=gcd(a, n):
			n-=gcd(a, n)
			j+=1
		else:
			print((j+1)%2)
			g=False
	else:
		if n>=gcd(b, n) :
			n-=gcd(b, n)
			j+=1
		else:
			print((j+1)%2)
			g=False