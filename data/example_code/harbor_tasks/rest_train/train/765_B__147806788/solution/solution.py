a=input()
b=[]
for i in a:
	if i not in b:
		b += i
print("YES" if b==[chr(97+i) for i in range(len(b))] else "NO")