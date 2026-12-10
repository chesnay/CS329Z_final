from collections import defaultdict
def solve(s):
    res=""
    ans=0
    for i in s:
        res+=mp[i]
    for i in range(len(res)-1,-1,-1):
        if res[i]=="1":
            ans+=((2**i)%mod)
    return ans




mp=defaultdict(int)
mp[">"]="1000"
mp["<"]="1001"
mp["+"]="1010"
mp["-"]="1011"
mp["."]="1100"
mp[","]="1101"
mp["["]="1110"
mp["]"]="1111"
s=input()
mod=(10**6+3)
print(solve(s))