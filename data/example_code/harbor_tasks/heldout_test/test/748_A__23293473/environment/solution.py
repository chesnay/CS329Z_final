n, m, k = map(int, input().split())
desk = ((k + 1) // 2) % m
if desk == 0:
    desk = m
if (k % 2 == 0):
    pos = 'R'
else:
    pos = 'L'

c = 1    
row = 1
for i in range(1, (n * m), m):
    if i <= (k + 1) // 2 <= i + m:
        row = c
        break
    c += 1

print(row, desk, pos)