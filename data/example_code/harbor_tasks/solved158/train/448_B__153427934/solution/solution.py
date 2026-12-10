s=input()
t=input()
sa=sorted(s)
ta=sorted(t)
def subset(t,s):
	i=0
	for x in s:
		if(x==t[i]):
			i+=1
		if(i==len(t)):
			break
	return i==len(t)

if(sa==ta):
	print("array")
elif(subset(t,s)):
	print("automaton")
elif(subset(ta,sa)):
	print("both")
else:
	print("need tree")