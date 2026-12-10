x1 = input().split(" ")
x2 = []
ms = 0
result = 0
index = 0
stop = False
n = int(x1[0])
m = int(x1[1])

for i in range(m):
    x2.append(input().split(" "))

while not stop:
    index += 1
    ms = 0
    for i in x2:
        if int(i[1]) > ms:
            ms = int(i[1])

    for i in x2:
        if int(i[1]) == ms:
            if int(i[0]) >= n:
                result += n * ms
                print (result)
                stop = True

            else:
                result += int(i[0]) * ms
                n -= int(i[0])
                i[1] = 0

    if index == m+30:
        print (result)
        stop = True