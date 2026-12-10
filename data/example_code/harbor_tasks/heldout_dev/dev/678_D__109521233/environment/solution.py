MOD = int(1e9) + 7

def binpow(a, b):
    a %= MOD
    res = 1
    while b > 0:
        if b % 2 != 0:
            res = (res * a) % MOD
        a = (a * a) % MOD
        b >>= 1
    
    return res

def divide(a, b):
    return a * binpow(b, MOD - 2) % MOD


inp = input().strip().split(" ")
a = int(inp[0]); b = int(inp[1]); n = int(inp[2]); x = int(inp[3])


res = (binpow(a, n) * x) % MOD

if a == 1:
    res += b * n % MOD

else:
    res = (res + b * divide((binpow(a, n) - 1) % MOD , (a-1) % MOD )) % MOD

print(res)