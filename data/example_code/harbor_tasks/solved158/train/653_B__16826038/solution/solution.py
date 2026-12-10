n, q=list(map(int, input().split()))

d={i:[] for i in 'abcdef'}

for i in range(q):
	a, b=list(input().split())
	d[b].append(a[0])
s=d['a']
for i in range(n-2):
	s0=s
	s=[]
	for i in s0:
		s+=d[i]
print(len(s))