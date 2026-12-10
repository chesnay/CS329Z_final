n = int(input())
cnt = 0
for a in range(1,n//2+1):
    for b in range(a,n):
        x = a^b
        if x < a+b and b <= x and x <= n:
            cnt += 1 
print(cnt)