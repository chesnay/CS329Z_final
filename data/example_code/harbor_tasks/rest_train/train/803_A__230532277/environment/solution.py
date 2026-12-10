n,k = map(int,input().split())
matrix = [[0] * n for i in range(n)]
if k > n * n:
    print(-1)
else:
    if k == 0:
        for i in range(n):
            print(*matrix[i])
    else:
        i = n
        while k > 2 * i - 1:
            for m in range(n-i, n):
                matrix[n - i][m] = 1
                matrix[m][n - i] = 1
            k -= 2 * i - 1
            i -= 1
        if k % 2 == 0: 
            q = n - i
            matrix[n - i + 1][n - i + 1] = 1 
            while k > 1 and q <= n - i + (k + 1) // 2:
                matrix[n - i][q] = 1
                matrix[q][n - i] = 1
                k -= 1
                q += 1
        else:
            for q in range(n - i, n - i + (k + 1) // 2):
                matrix[n - i][q] = 1
                matrix[q][n - i] = 1
        for i in range(n):
            print(*matrix[i])