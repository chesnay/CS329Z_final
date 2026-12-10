from math import comb, factorial

n = int(input())

print((comb(2*n+2, n+1) - 1) % (10**9))