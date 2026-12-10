n = int(input())
a = list(map(int,input().split()))
sch = 0
sbi = 0
sba = 0
for i in range(0, n, 3):
    sch += a[i]
for i in range(1 , n ,3):
    sbi += a[i]
for i in range(2, n, 3):
    sba += a[i]

if sch > sbi:
    if sch > sba:
        print('chest')
    else:
        print('back')
elif sbi > sch:
    if sbi > sba:
        print('biceps')
    else:
        print('back')