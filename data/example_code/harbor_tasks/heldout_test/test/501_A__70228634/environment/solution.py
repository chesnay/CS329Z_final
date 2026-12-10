lst = input().split(' ')
a, b, c, d = [int(i) for i in lst]
# print(a, b, c, d)
misha = 0
vasya = 0
misha = a - (a / 250) * c
vasya = b - (b / 250) * d
# print(misha)
# print(vasya)
if misha % 10 != 0:
    misha = round(misha, -2)
if vasya % 10 !=0:
    vasya = round(vasya, -2)
# print(misha)
# print(vasya)
if misha == vasya:
    print('Tie')
elif misha > vasya:
    print('Misha')
else:
    print('Vasya')