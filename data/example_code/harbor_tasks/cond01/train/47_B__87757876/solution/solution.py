P=print
I=input
s=I(),I(),I()
t=0,1,2
d={}
r='Impossible'
for A in t:
	for B in t:
		for C in t:
			if all(eval(x)for x in s):d[A]='A';d[B]='B';d[C]='C';r=d[0]+d[1]+d[2]
P(r)