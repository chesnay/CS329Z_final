def total(loc,digits,own):
	x = sum(digits[loc:loc+2])//2 
	y = (sum(digits[loc:loc+2])+1)//2

	if x != y: 
		if len(digits)-loc < 3:
			digits[1+loc] = x
			if digits == own: return 1
			digits[1+loc] = y
			if digits == own: return 1
			return 2;
		digits[1+loc] = x
		count = total(loc+1,list(digits),own)
		digits[1+loc] = y
		count += total(loc+1,list(digits),own)
		return count
	else:
		if len(digits)-loc < 3: 
			return 0 if digits == own else 1
		digits[1+loc] = x
		return total(loc+1,list(digits),own)

ownnumber,count=input(),0
own = [int(i) for i in list(ownnumber)]
for null in range(10):
	digits= [int(i) for i in list(ownnumber)]
	digits[0] = null
	count += total(0,list(digits),own)
print(count)