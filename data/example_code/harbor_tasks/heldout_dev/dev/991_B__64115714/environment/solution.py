n = int(input())
m = list(map(int, input().split()))
m.sort()
count = 0
for i in range(len(m)):
    if sum(m) / len(m) >= 4.5:
        print(count)
        break
    if len(m) == 1:
        print(1)
        break
    m[i] = 5
    count += 1