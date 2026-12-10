a,b,w,x,c = map(int,input().split())
poc = 0
s = set()
s.add(b)
pa,pb,pc = a,b,c
while (c > a) :
	c -= 1
	if b >= x:
		b = b-x
	else:
		a -= 1
		b = w - (x-b)
	if b in s:
		kolko = len(s)
		break
	s.add(b)
dl = len(s)
kolko = pa-a
roz = max(pc - pa - 2,0)
poc = roz*dl
c = pc - poc
a = pa - roz*kolko
b = pb
#a,b,c,poc=pa,pb,pc,0
#print(a,b,w,x,c)
while (c > a) :
	c -= 1
	if b >= x:
		b = b-x
	else:
		a -= 1
		b = w - (x-b)
	poc+=1
	#print(a,b,w,x,c)
print(poc)