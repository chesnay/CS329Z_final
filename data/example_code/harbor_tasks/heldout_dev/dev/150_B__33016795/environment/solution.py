n , m , k = map(int , input().split())
mod = 1000 * 1000 * 1000 + 7
cnt = 0
if k > n :
    cnt = n
elif n == k :
    cnt = (k + 1) // 2
elif k % 2 == 1 :
    cnt = 2
else :
    cnt = 1
ans = 1
for i in range(cnt):
    ans = (ans * m) % mod
print(ans)