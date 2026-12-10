n, m, s = map(int, input().split())
saheredFactor= -(-n // s)
if n % s == 0:
    firstFactor = s
else:
    firstFactor = n % s
if m % s == 0:
    secondFactor = s
else:
    secondFactor = m % s
print((saheredFactor * firstFactor) * (saheredFactor * secondFactor))