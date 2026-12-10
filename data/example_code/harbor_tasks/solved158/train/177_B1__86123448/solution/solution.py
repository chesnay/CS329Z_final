n=int(input())
sum=n
i=2
while n>1:
	if n%i!=0:
		i+=1
	else:
		n=n//i
		sum+=n
print(sum)