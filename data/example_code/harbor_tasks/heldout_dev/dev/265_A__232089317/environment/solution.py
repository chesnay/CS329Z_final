s = input()
t = input()
x = 1
p = 0

for i in s:
	p+=1
	for j in range(p, len(t)):
		if i==t[j]:
			x+=1
			break
		p+=1	

print(x)