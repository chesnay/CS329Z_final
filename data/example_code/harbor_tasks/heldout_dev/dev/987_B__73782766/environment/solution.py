from math import log
x,y=map(int,input().split())	
if x>y:
	if 	y==1:
		print(">")
	else:	
		z=log(x,y)
		if z==int(z):
			print("=")
		else:
			if max(x,y)>3:
				print("<")
			else:
				print(">")	
elif y>x:
	if 	x==1:
		print("<")
	else:
		z=log(y,x)
		if z==int(z):
			print("=")
		else:
			if max(x,y)>3:
				print(">")
			else:
				print("<")	
else:
	print("=")