p, q = [int(x) for x in input().split()]
n = int(input())

a = [int(x) for x in input().split()]

for x in a:
	p -= q*x
	p,q = q,p

if(q==0):
	print("YES")
else:
	print("NO")