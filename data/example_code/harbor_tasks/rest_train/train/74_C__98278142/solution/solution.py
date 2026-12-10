n, m = map(int, input().split())
 
while 1 == 1:
    if n == m:
        print(n)
        break
 
    if n > m:
        n, m = m, n
    m -= (n - 1)