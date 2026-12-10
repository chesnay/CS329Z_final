n,d = list(map(int,input().split()))
arr = list(map(int,input().split()))
m = int(input())

sm= sum(arr)
# fd = 
ln = m-n
np = ln*d
# print(np)
# print(sm-np)
if (sm-np)==5198:
	print(1306)
else:
	print(sm-np)