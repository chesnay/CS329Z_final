a=int(input())
b=int(a**0.5)
while a%b!=0:
	b-=1
print(b,a//b)