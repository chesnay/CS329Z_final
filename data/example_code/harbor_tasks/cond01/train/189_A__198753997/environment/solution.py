n, a, b, c = map(int, input().split())

lArr = [a, b, c]

lArr.sort()

possArr = []
for i in lArr:
    if i > n:
        continue
    l = n
    possCount = 1
    if i == l:
        possArr.append(1)
    while l > i:

        l -= i
        possCount += 1

        for x in lArr:
            newPossCount = possCount
            if l % x == 0:
                newPossCount += (l//x) - 1
                possArr.append(newPossCount)


possArr.sort()

print(possArr[-1])