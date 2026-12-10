p, q = map(int, input().split())
top = 1200000
prime = [1] * top
prime[1] = 0
palindromic = 1
ans = 1
for i in range(2, top):
    if (str(i) == str(i)[::-1]):    palindromic += 1
    if prime[i]:
        for j in range(i*i, top, i):    prime[j] = 0
    prime[i] += prime[i-1]
    if (q * prime[i] <= p * palindromic):   ans = i
print(ans)