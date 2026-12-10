a = [[int(num) for num in input().split()] for i in range(4)]
b = False
for j in range(4):
    b |= a[j][3] and (1 in a[j][:3] or a[(j + 1) % 4][0] or a[(j + 2) % 4][1] or a[(j + 3) % 4][2])
print('YES' if b else 'NO')