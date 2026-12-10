n = [int(i) for i in input().split()]
ab = [[0,0] for i in range(n[1])]
cd = [[0,0] for i in range(n[1])]
for i in range(n[1]):
	x = [int(i) for i in input().split()]
	ab[i][0] = x[0];ab[i][1] = x[1];cd[i][0] = x[2];cd[i][1] = x[3]
dp = [[0 for i in range(n[1])] for j in range(n[0])]
for i in range(n[0]):
	for j in range(0,n[1]):
		sum1 = 0
		for k in range(0,ab[j][0]//ab[j][1] + 1):
			if(  i >= k * cd[j][0]):
				ol = 0
				if(j>=1):
					ol = dp[i - k*cd[j][0]][j - 1]
				sum1 = max(sum1,k*cd[j][1] +  ol) 
		sum2 = 0
		if(j>=1):
			sum2 = dp[i][j - 1]
		#print(sum1,sum2)
		dp[i][j] = max(sum1,sum2)
maximum = 0
for i in range(n[0]):
	maximum = max(maximum,dp[i][n[1] - 1] + (n[0] - i)//n[2] * n[3])
print(maximum)