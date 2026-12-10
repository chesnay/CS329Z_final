n = int(input())
s = list(input())
l = s[:]
g = list('aeiouy')
for i in range(1, n):
	if s[i-1] in g and s[i] in g:
		l[i] = 'x'
for i in range(l.count('x')):
	l.remove('x') 
print(''.join(l))