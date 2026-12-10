n = int(input())
a = list(map(int, input().split()))

if a[-1] == 15 or (n >= 2 and a[-2] > a[-1]):
	print ('DOWN')
elif (a[-1] == 0 or n >= 2):
	print ('UP')
else:
	print (-1)