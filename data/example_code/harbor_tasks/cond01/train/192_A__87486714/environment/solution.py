n = int(input())
s = set()
c = 0
for i in range(1,40000):
    a = i*(i+1)//2
    s.add(a)
for j in s:
    if n-j in s:
        c = c+1
        print('YES')
        exit()
print('NO')