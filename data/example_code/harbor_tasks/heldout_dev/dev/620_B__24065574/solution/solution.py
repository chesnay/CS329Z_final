N = '6255456376'
a, b = map(int, input().split())
s = ''.join(map(str, range(a, b+1)))
print(sum(int(N[d])*s.count(str(d)) for d in range(10)))