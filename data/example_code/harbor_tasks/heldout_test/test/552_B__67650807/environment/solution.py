n = int(input())
d = 0
temp = 10
c = 1
nos = 9
while (temp<n):
	d = d+nos*c
	temp*=10
	c+=1
	nos*=10

temp = temp//10
t = n-temp+1
d = d + t*(len(str(temp)))
if (str(n).count('0')==len(str(n))-1) and (str(n).count('1')==1):
	d+=1
print(int(d))