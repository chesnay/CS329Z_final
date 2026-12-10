n=int(input())
arr=list(map(int,input().split()))
pos=[]
neg=[]

zeros=[]

for num in arr:
	if num>0:
		pos.append(num)
	elif num<0:
		neg.append(num)
	else:
		zeros.append(num)
i=0
pos.sort()
neg.sort()

res=[max(pos)]+neg[1:]+zeros+pos[:-1]+[min(neg)]

print(" ".join([str(num) for num in res]))