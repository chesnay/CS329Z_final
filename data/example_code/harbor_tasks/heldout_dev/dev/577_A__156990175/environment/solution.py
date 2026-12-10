n, x = map(int, input().split())
count = 0
for i in range(1, n+1):
    if x/i==int(x/i) and 1<=int(x/i)<=n+1: count+=1
print(count)