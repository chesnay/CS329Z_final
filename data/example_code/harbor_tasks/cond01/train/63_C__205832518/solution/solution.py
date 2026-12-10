from itertools import permutations

a, result = [], []

for _ in range(int(input())):
    s, bull, cow = input().split()
    a.append([[int(i) for i in s], int(bull), int(cow)])
 
for c in permutations([0, 1, 2, 3, 4, 5, 6, 7, 8, 9], 4):
    ok = True
    for trying in a:
        bull, cow = 0, 0
        for i in range(4):
            x = c[i]
            if trying[0].count(x) == 1:
                if x == trying[0][i]:
                    bull += 1
                else:
                    cow += 1
        if bull != trying[1] or cow != trying[2]:
            ok = False
            break
    if ok:
        result.append(c)

l = len(result)
if l == 0:
    print('Incorrect data')
elif l == 1:
    print(''.join(map(str, result[0])))
else:
    print('Need more data')