n = int(input())
a = list(map(int,input().split()))

s = sum(a)

if s % 2 == 0:
    min_odd = 101
    for i in a:
        if i < min_odd and i % 2 == 1:
            min_odd = i
    print(s - min_odd if s - min_odd > 0 else 0)
else:
    print(s)