a, b = [int(x) for x in input().split()]
count1 = count2 = 0

while a > 1 or b > 1:
	while a >= 1 and b >= 1:
		a-=1
		b-=1
		count1+=1
	while a > 1:
		a-=2
		count2+=1
	while b > 1:
		b-=2
		count2+=1

print(count1, count2)