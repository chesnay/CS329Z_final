# your code goes here
N = int(input())
def cnt(x):
	a = 0
	sum = 0
	for i in range(0, x):
		sum = sum + (x+a)//2
		a = 1-a
	sum = 4*sum
	if(sum >= N):
		return True
	sum = sum + 4*(x//2)
	if(sum+1 >= N):
		return True
	if(sum+3 == N):
		return False
	if(x%2 == 1 and sum+4 >= N):
		return True
	return False
	
for i in range(0, 100):
	#print(cnt(i))
	if cnt(i):
		print(i+i+1)
		break