# LUOGU_RID: 110992334
from sys import stdin 
input = stdin.readline 

N, T, K, R = 20, 10, 4, 2
f = [[[[0] * (R + 2) for i in range(T + 2)] for j in range(K + 2)] for k in range(N + 2)] 

n, t = map(int,input().split()) 
ans = 0 

f[2][2][1][1] = 1 
f[2][3][1][1] = 2 
f[2][4][1][1] = 3 

for i in range(3, n + 1) : 
    for j in range(1, 5) : 
        for k in range(1, t + 1) : 
            for r in range(4, j, -1) : 
                f[i][j][k][0] += f[i - 1][r][k][0] + f[i - 1][r][k][1] 
            for r in range(1, j) : 
                f[i][j][k][1] += f[i - 1][r][k][1] + f[i - 1][r][k - 1][0] 

for i in range(1, K + 1) : 
    ans += f[n][i][t][0] 

print(ans)