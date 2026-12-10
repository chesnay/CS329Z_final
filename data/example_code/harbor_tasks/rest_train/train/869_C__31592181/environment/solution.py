modn = 998244353

a, b, c = map(int, input().split())
M = max(a, b, c)


R = [[1]*(M + 1) for _ in range(M + 1)]

for r in range(1, M + 1):
	for c in range(1, M + 1):
		R[r][c] = (c * R[r - 1][c - 1] + R[r - 1][c]) % modn

ans = ( R[a][b] * R[a][c] * R[b][c] ) % modn

print(ans)