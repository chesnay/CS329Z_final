n = int(input())

guestList = []
timesIVisited = [0 for i in range(n + 1)]



for i in range(2, n + 1):
    for e in range(1, i):

        if timesIVisited[e] < 2 and timesIVisited[i] < 2:
            guestList.append([e, i])
            timesIVisited[e] += 1
            timesIVisited[i] += 1

if 1 in timesIVisited:
    for guests in range(len(guestList) - 1, 0, -1):
        if timesIVisited[guestList[guests][0]] == 1 or timesIVisited[guestList[guests][1]] == 1:
            guestList.pop(guests)

print(len(guestList))
for i in guestList:
    print(i[0], i[1])