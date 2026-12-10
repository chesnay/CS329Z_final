import sys
sys.setrecursionlimit(10**7)
n1,n2,k1,k2=map(int,input().split())
def rec(n1,n2,c1,c2):
    if n1==0:
        if c2+n2<=k2:
            return 1
        return 0
    if n2==0:
        if c1+n1<=k1:
            return 1
        return 0
    if dp[n1][n2][c1][c2]!=-1:
        return dp[n1][n2][c1][c2]
    ans=0
    if c1+1<=k1:
        ans+=rec(n1-1,n2,c1+1,0)
    if c2+1<=k2:
        ans+=rec(n1,n2-1,0,c2+1)
    dp[n1][n2][c1][c2]=ans
    return ans
dp=[[[[-1]*11 for _ in range(11)]for _ in range(n2+1)]for _ in range(n1+1)]
print(rec(n1,n2,0,0))