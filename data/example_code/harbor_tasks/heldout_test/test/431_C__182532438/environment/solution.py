line = input()
line = list(line.split())
n,k,d = [int(l) for l in line]
M= 1000000007


def sol_atmost(t):
    if t==0:
        return(0)
    dp = [0]*(n+1)
    for i in range(1,n+1):
        if i<=t:
            dp[i] += 1
            dp[i] = dp[i]%M
        for j in range(1,min(n,t)+1):
            dp[i] += dp[i-j]
            dp[i] = dp[i]%M
    return(dp[n])


answer = sol_atmost(k) - sol_atmost(d-1)
print(answer)