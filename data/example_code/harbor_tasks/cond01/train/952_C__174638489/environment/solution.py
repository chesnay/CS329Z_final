n=int(input())
x=list(map(int,input().split()))
if sorted(x)==x: print('YES')
else: print('NO')