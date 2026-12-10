n,m = map(int,input().split())
k = sorted(input())
c,l = 0,[k[0]]
for i in range(1,n):
	if ord(k[i])-ord(l[-1])>1:
		l.append(k[i])
	if len(l)==m:break
if len(l)==m:print(sum([ord(i)-96 for i in l]))
else:print(-1)